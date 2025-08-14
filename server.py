"""
Druid Fortune API Server
Doğum tarihine göre Kelt Ağaç Takvimi tabanlı fal üretimi ve (isteğe bağlı) doğa fotoğrafı analizleri.
Google Gemini AI kullanarak zenginleştirilmiş druid tarzı yorumlar üretir.

Bu dosya ana FastAPI uygulamasını, middleware katmanlarını, yardımcı fonksiyonları ve
uç noktaları (endpoints) içerir.
"""

import os
import io
import asyncio  # (Şu an sınırlı kullanılıyor; ileri işlerde zamanlayıcı / background task için hazır)
import logging
from datetime import datetime, date
from typing import Optional

import uvicorn
import httpx
import PIL.Image
import google.generativeai as genai
from dotenv import load_dotenv

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from pydantic import BaseModel

# Import Celtic Calendar
from celtic_calendar import CelticTreeCalendar

# Ortam değişkenlerini yükle (örn. GOOGLE_API_KEY .env dosyasından)
load_dotenv()

# ========== Yapılandırma Bayrakları ==========
# AI'yı kapatmak için ortam değişkeni: DISABLE_AI=1
# Harici kimlik doğrulamayı atlamak için: SKIP_EXTERNAL_AUTH=1
DISABLE_AI = os.getenv("DISABLE_AI", "0") == "1"
SKIP_EXTERNAL_AUTH = os.getenv("SKIP_EXTERNAL_AUTH", "0") == "1"

# Google Gemini yapılandırması (AI çağrıları için gerekli API anahtarı)
AI_ENABLED = False
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if DISABLE_AI:
    logging.warning("AI devre dışı bırakıldı (DISABLE_AI=1).")
elif not GOOGLE_API_KEY:
    logging.warning("GOOGLE_API_KEY bulunamadı. AI pasif, fallback kullanılacak.")
else:
    try:
        genai.configure(api_key=GOOGLE_API_KEY)
        _test_model = genai.GenerativeModel("gemini-1.5-flash")  # basit doğrulama
        AI_ENABLED = True
        logging.info("Gemini AI etkin.")
    except Exception as _e:
        logging.error(f"Gemini yapılandırma hatası: {_e}; AI pasif.")

# Loglama yapılandırması (gün bazlı log dosyası + konsol çıkışı)
log_dir = "logs"
os.makedirs(log_dir, exist_ok=True)
log_filename = f"{log_dir}/{datetime.now().strftime('%Y-%m-%d')}.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# FastAPI uygulaması oluşturuluyor
app = FastAPI(
    title="🌳 Druid Fortune API",
    description="Celtic Tree Calendar based fortune telling using birth dates and AI",
    version="1.0.0"
)

# Kelt Ağaç Takvimi sınıfını başlat
celtic_calendar = CelticTreeCalendar()

# Pydantic models for request/response
class BirthDateRequest(BaseModel):
    """Tek doğum tarihi alan istek modeli (şu an kullanılmıyor fakat geleceğe dönük)."""
    birth_date: str  # Format: "YYYY-MM-DD"
    
class TreeFortuneRequest(BaseModel):
    """Ağaç falı isteği: kullanıcının ve opsiyonel partnerin doğum tarihi."""
    birth_date: str
    partner_birth_date: Optional[str] = None

# CORS middleware (frontend farklı origin'den istek atarsa kabul etmek için)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication Middleware
# Amaç: Korunan endpoint'lerde dış servis (Numina) ile token doğrulama.
# Not: Statik dosyalar ve halka açık API uçları hariç tutulur.
class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip authentication for root, docs, static files, and API endpoints
        if (request.url.path in ["/", "/docs", "/openapi.json", "/health"] or 
            request.url.path.startswith("/static/") or 
            request.url.path.startswith("/tree-fortune") or
            request.url.path.startswith("/compatibility") or
            request.url.path.startswith("/all-trees")):
            return await call_next(request)
        
        # Check for Authorization header
        auth_header = request.headers.get("authorization")
        if not auth_header or not auth_header.startswith('Bearer '):
            return JSONResponse(
                status_code=401,
                content={"detail": "Missing or invalid authorization header"}
            )
        
        token = auth_header[7:]  # Remove 'Bearer ' prefix
        
        try:
            # Numina API üzerinden token geçerliliğini kontrol et
            async with httpx.AsyncClient() as client:
                headers = {"Authorization": f"Bearer {token}"}
                response = await client.get(
                    "https://numina.polo-plus.com/api/user",
                    headers=headers,
                    timeout=10.0
                )
                
                if response.status_code != 200:
                    logger.warning(f"Authentication failed: {response.status_code}")
                    return JSONResponse(
                        status_code=401,
                        content={"detail": "Invalid authentication token"}
                    )
                
                user_data = response.json()
                if user_data.get("status") != "true":
                    logger.warning(f"User authentication status false")
                    return JSONResponse(
                        status_code=401,
                        content={"detail": "User authentication failed"}
                    )
                
                # Store user data in request state
                request.state.user = user_data.get("user")
                logger.info(f"User authenticated: {request.state.user.get('email', 'unknown')}")
                
        except httpx.TimeoutException:
            logger.error("Authentication timeout")
            return JSONResponse(
                status_code=503,
                content={"detail": "Authentication service timeout"}
            )
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            return JSONResponse(
                status_code=500,
                content={"detail": "Authentication service error"}
            )
        
        return await call_next(request)

# Service Order Middleware for Druid Fortune
# Amaç: Kullanıcı yetkili ise druid servisi için otomatik sipariş ve konuşma (conversation) oluşturma.
# Bu middleware başarısız olursa isteği bloklamaz, sadece log yazar ve devam eder.
class DruidServiceOrderMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip for non-protected endpoints
        if request.url.path in ["/", "/docs", "/openapi.json"]:
            return await call_next(request)
        
        auth_header = request.headers.get("authorization")
        if not auth_header:
            return await call_next(request)
        
        token = auth_header[7:] if auth_header.startswith('Bearer ') else None
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {"Authorization": f"Bearer {token}"}
                
                # Get services list
                services_response = await client.get(
                    "https://numina.polo-plus.com/api/services",
                    headers=headers,
                    timeout=10.0
                )
                
                if services_response.status_code == 200:
                    services_data = services_response.json()
                    
                    # Find "Druid Falı" service
                    druid_service = None
                    for service in services_data.get("data", []):
                        if "druid" in service.get("name", "").lower() or "doğa" in service.get("name", "").lower():
                            druid_service = service
                            break
                    
                    if not druid_service:
                        logger.warning("Druid Fortune service not found")
                        return JSONResponse(
                            status_code=404,
                            content={"detail": "Druid Fortune service not available"}
                        )
                    
                    # Create order
                    order_data = {
                        "service_id": druid_service["id"],
                        "quantity": 1
                    }
                    
                    order_response = await client.post(
                        "https://numina.polo-plus.com/api/orders",
                        headers=headers,
                        json=order_data,
                        timeout=10.0
                    )
                    
                    if order_response.status_code == 201:
                        order_result = order_response.json()
                        request.state.order = order_result.get("data")
                        
                        # Start conversation
                        conversation_data = {
                            "order_id": request.state.order["id"],
                            "title": "🌳 Druid Falı Seansı"
                        }
                        
                        conv_response = await client.post(
                            "https://numina.polo-plus.com/api/conversations",
                            headers=headers,
                            json=conversation_data,
                            timeout=10.0
                        )
                        
                        if conv_response.status_code == 201:
                            conv_result = conv_response.json()
                            request.state.conversation = conv_result.get("data")
                            logger.info(f"Druid conversation started: {request.state.conversation['id']}")
                    
                    elif order_response.status_code == 403:
                        logger.warning("Insufficient balance for druid fortune")
                        return JSONResponse(
                            status_code=403,
                            content={"detail": "Insufficient balance for druid fortune reading"}
                        )
                
        except Exception as e:
            logger.error(f"Service order error: {str(e)}")
            # Continue without order if there's an error
        
        return await call_next(request)

# Middleware'leri uygulamaya ekle (sıralama önemli olabilir)
app.add_middleware(DruidServiceOrderMiddleware)
app.add_middleware(AuthMiddleware)

# Druid wisdom and fortune generation
def get_druid_prompt(fortune_type: str = "nature") -> str:
    """İstenen fal türüne göre (doğa / ay / element / hayvan) AI prompt metni üretir."""
    
    base_prompt = """
    Sen eski Kelt druidlarından birisisin. Doğa ile derin bağlantın var ve antik bilgelik sahibisin.
    Kelt geleneği, doğa döngüleri ve element bilgeliği konularında uzmansın.
    
    Bu görseli druid bilgeliği ile analiz et ve aşağıdaki unsurları içeren bir fal ver:
    """
    
    if fortune_type == "nature":
        return base_prompt + """
        🌿 DOĞA FALI ANALİZİ:
        - Görseldeki doğal unsurları (ağaç, bitki, taş, su vb.) tanımla
        - Her unsurun Kelt kültüründeki anlamını açıkla
        - Mevsimsel enerjiyi değerlendir
        - Doğanın sana verdiği mesajı çöz
        - Hangi elementi (Toprak, Su, Ateş, Hava) temsil ettiğini belirt
        - Bir totem hayvan öner
        - Gelecek için doğa tabanlı öneriler ver
        
        Formatı: Başlığı "🌳 Druid Bilgeliği - Doğa Falın 🌳" olsun.
        Kelt sembolleri ve doğa metaforları kullan.
        Sonunda hangi element ve totem hayvan olduğunu belirt.
        """
    
    elif fortune_type == "moon":
        return base_prompt + """
        🌙 AY DÖNGÜSÜ FALI:
        - Mevcut ay fazını görselden çıkar veya bugünkü ay fazını kullan
        - Ay döngüsünün bu aşamasının anlamını açıkla
        - Kelt takvimindeki yerini belirt
        - Bu ay fazında yapılması gereken ritüeller
        - Ay enerjisinin kişi üzerindeki etkisi
        - Gelecek ay döngüsü için öneriler
        
        Formatı: "🌙 Ay Druidinin Kehaneti 🌙" başlığı ile başla.
        """
    
    elif fortune_type == "elements":
        return base_prompt + """
        🔥 ELEMENT FALI:
        - Görseldeki 4 elementi (Toprak, Su, Ateş, Hava) analiz et
        - Hangi element dominant, hangisi eksik?
        - Element dengesi nasıl kurulabilir?
        - Her elementin kişi üzerindeki etkisi
        - Element uyumu önerileri
        - Kişisel element profili çıkar
        
        Formatı: "🔥 Element Druidinin Bilgeliği 🔥" başlığı ile başla.
        """
    
    elif fortune_type == "animals":
        return base_prompt + """
        🐺 TOTEM HAYVAN FALI:
        - Görselden hayvan enerjisi çıkar veya uygun totem hayvan belirle
        - Bu hayvanın Kelt kültüründeki anlamı
        - Hayvanın kişilik özellikleri ve kişiye verdiği güç
        - Hayvan ruhundan gelen mesajlar
        - Bu hayvan ruhuyla nasıl bağlantı kurulur?
        - Hayvan rehberinin uyarıları ve önerileri
        
        Formatı: "🐺 Totem Hayvan Druidinin Kehaneti 🐺" başlığı ile başla.
        """
    
    return base_prompt + """
    Genel druid bilgeliği ver ve doğa ile bağlantıyı güçlendirecek öneriler sun.
    """

async def resize_image(image: PIL.Image.Image, max_dim: int = 384) -> bytes:
    """Görüntüyü maliyet / hız optimizasyonu için yeniden boyutlandırır (maks boyut max_dim)."""
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Resize if too large
    if max(image.size) > max_dim:
        image.thumbnail((max_dim, max_dim), PIL.Image.Resampling.LANCZOS)
    
    # Convert to bytes
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format='JPEG', quality=85)
    return img_byte_arr.getvalue()

def analyze_nature_image(image_bytes: bytes, fortune_type: str = "nature") -> str:
    """Doğa fotoğrafını AI ile analiz eder; AI kapalı veya hata varsa fallback döner."""
    if not AI_ENABLED:
        return generate_fallback_druid_fortune(fortune_type)
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        image_part = {"mime_type": "image/jpeg", "data": image_bytes}
        prompt = get_druid_prompt(fortune_type)
        response = model.generate_content([prompt, image_part])
        logger.info(f"Druid {fortune_type} fortune generated successfully")
        return (response.text or '').strip() or generate_fallback_druid_fortune(fortune_type)
    except Exception as e:
        logger.error(f"Druid fortune generation error: {str(e)} - fallback")
        return generate_fallback_druid_fortune(fortune_type)
def generate_fallback_tree_fortune(tree: dict, characteristics: dict) -> str:
    """AI hata verdiğinde ağaç bilgilerine dayalı statik yedek fal üretir."""
    return f"""
🌳 {tree['symbol']} {tree['name']} Falın {tree['symbol']} 🌳

Antik druidların bilgeliği sana ulaşıyor... {tree['name']} ağacının gücü seninle!

🍃 Ağacının Mesajı:
{tree['meaning']} enerjisi hayatında güçlü bir şekilde hissediliyor. {tree['element']} elementinin etkisiyle, doğal kişiliğin ortaya çıkıyor.

🌿 Kişilik Özelliklerini:
{' | '.join(characteristics['personality'])}

💪 Güçlü Yönlerini Kullan:
{' | '.join(characteristics['strengths'])}

🎯 Yaşam Alanları:
• Kariyer: {characteristics['career']}
• Aşk Hayatı: {characteristics['love']}
• Sağlık: {characteristics['health']}

🎨 Şanslı Renklerin: {', '.join(characteristics['lucky_colors'])}
🔢 Şanslı Sayıların: {', '.join(map(str, characteristics['lucky_numbers']))}

🌳 Druid Önerisi:
{tree['name']} ağacının enerjisine bağlan. Doğada zaman geçir ve içindeki gücü keşfet.
"""

def generate_fallback_druid_fortune(fortune_type: str = "nature") -> str:
    """AI başarısız olduğunda seçilen fal türüne göre genel yedek içerik döndürür."""
    fortunes = {
        "nature": """
🌳 Druid Bilgeliği - Doğa Falın 🌳

Antik ağaçların fısıltıları bana ulaşıyor... Doğa sana güçlü bir mesaj gönderiyor.

🍃 Doğanın Mesajı:
Etrafındaki doğal güçler seni destekliyor. Şu anda Toprak elementinin etkisi altındasın - kararlılık ve bereket zamanı. Meşe ağacının gücü seninle olsun, sabır ve azimle hedeflerine ulaşacaksın.

🌙 Druid Önerisi:
Doğa ile daha fazla zaman geçir. Yalın ayak toprakta yürü, ağaçlara dokun, rüzgarı dinle.

Element: Toprak 🌍
Totem Hayvan: Kartal 🦅
""",
        "moon": """
🌙 Ay Druidinin Kehaneti 🌙

Gümüş ışığın rehberliğinde, ay döngüsünün sırları açılıyor...

Şu anda büyüyen ayın etkisi altındasın. Bu, yeni başlangıçlar ve büyüme zamanı. Ay tanrıçası seni kutsayıp, gizli bilgelik veriyor.

Önümüzdeki döngüde büyük değişimler var. Sezgilerine güven.

🌙 Ay Tanrıçasının Uyarısı: Gece saatlerinde daha güçlüsün.
""",
        "elements": """
🔥 Element Druidinin Bilgeliği 🔥

Dört element senin etrafında dans ediyor...

🌍 Toprak: Güçlü (Kararlılık)
💧 Su: Dengeli (Duygular) 
🔥 Ateş: Zayıf (Tutku eksik)
💨 Hava: Güçlü (İletişim)

Ateş elementini güçlendirmelisin. Daha tutkulu olmalısın!
""",
        "animals": """
🐺 Totem Hayvan Druidinin Kehaneti 🐺

Ruh hayvanların seninle iletişim kurmaya çalışıyor...

Totem Hayvanın: Kurt 🐺
- Liderlik gücü
- Aile bağlılığı  
- Güçlü sezgi
- Özgürlük ruhu

Kurtun bilgeliği sana rehberlik edecek. Çıt seslerini dinle.
"""
    }
    
    return fortunes.get(fortune_type, fortunes["nature"])

# Statik dosyalar için proje dizini referansı
import pathlib
script_dir = pathlib.Path(__file__).parent.absolute()
static_dir = script_dir / "static"

# Statik dosya servis etme (HTML / JS / CSS)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.get("/")
async def root():
    """Ana sayfayı (frontend arayüz) döndürür."""
    return FileResponse(str(static_dir / 'index.html'))

@app.get("/health")
async def health():
    """Servis sağlık kontrolü ve meta bilgi döndürür."""
    return {
        "message": "🌳 Druid Fortune API is running - Celtic Tree Calendar Ready",
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "total_trees": len(celtic_calendar.tree_periods)
    }

@app.post("/tree-fortune")
async def get_tree_fortune(request: TreeFortuneRequest):
    """Doğum tarihine göre kullanıcının Kelt ağacını, özelliklerini ve AI falını döndürür."""
    try:
        # Parse birth date
        birth_date = datetime.strptime(request.birth_date, "%Y-%m-%d").date()
        
        # Get tree for birth date
        tree = celtic_calendar.get_tree_by_date(birth_date)
        if not tree:
            raise HTTPException(status_code=400, detail="Invalid birth date")
        
        # Get tree characteristics
        characteristics = celtic_calendar.get_tree_characteristics(tree['name'])
        
        # Get age influence
        age_influence = celtic_calendar.calculate_age_tree_influence(birth_date)
        
        # Compatibility check if partner date provided
        compatibility = None
        if request.partner_birth_date:
            try:
                partner_date = datetime.strptime(request.partner_birth_date, "%Y-%m-%d").date()
                partner_tree = celtic_calendar.get_tree_by_date(partner_date)
                if partner_tree:
                    compatibility = celtic_calendar.get_compatibility(tree['name'], partner_tree['name'])
                    compatibility['partner_tree'] = partner_tree
            except:
                pass
        
        # Generate AI fortune using Gemini
        ai_fortune = await generate_tree_ai_fortune(tree, characteristics, age_influence)
        
        result = {
            "success": True,
            "birth_date": request.birth_date,
            "tree": tree,
            "characteristics": characteristics,
            "age_influence": age_influence,
            "ai_fortune": ai_fortune,
            "compatibility": compatibility
        }
        
        logger.info(f"Tree fortune generated for {birth_date} -> {tree['name']}")
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    except Exception as e:
        logger.error(f"Tree fortune error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate tree fortune")

@app.get("/all-trees")
async def get_all_trees():
    """Tüm ağaçların dönem + karakteristik bilgilerini listeler."""
    trees_info = []
    for tree in celtic_calendar.tree_periods:
        characteristics = celtic_calendar.get_tree_characteristics(tree['name'])
        trees_info.append({
            "tree": tree,
            "characteristics": characteristics
        })
    
    return {
        "success": True,
        "total_trees": len(trees_info),
        "trees": trees_info
    }

@app.post("/compatibility")
async def check_compatibility(
    birth_date1: str = Form(...),
    birth_date2: str = Form(...)
):
    """İki doğum tarihi arasındaki ağaç uyumluluğunu hesaplar."""
    try:
        date1 = datetime.strptime(birth_date1, "%Y-%m-%d").date()
        date2 = datetime.strptime(birth_date2, "%Y-%m-%d").date()
        
        tree1 = celtic_calendar.get_tree_by_date(date1)
        tree2 = celtic_calendar.get_tree_by_date(date2)
        
        if not tree1 or not tree2:
            raise HTTPException(status_code=400, detail="Invalid birth dates")
        
        compatibility = celtic_calendar.get_compatibility(tree1['name'], tree2['name'])
        
        return {
            "success": True,
            "person1": {"birth_date": birth_date1, "tree": tree1},
            "person2": {"birth_date": birth_date2, "tree": tree2},
            "compatibility": compatibility
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    except Exception as e:
        logger.error(f"Compatibility check error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to check compatibility")

async def generate_tree_ai_fortune(tree: dict, characteristics: dict, age_influence: dict) -> str:
    """Ağaç + yaş etkisi + karakteristik bilgileriyle AI'dan detaylı fal üretir."""
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = f"""
        Sen antik Kelt druidlarından birisisin ve Celtic Tree Calendar uzmanısın.
        
        Kişinin ağaç türü: {tree['name']} ({tree['english_name']})
        Ağaç elementi: {tree['element']}
        Ağaç anlamı: {tree['meaning']}
        Kişilik özellikleri: {', '.join(characteristics['personality'])}
        Güçlü yönleri: {', '.join(characteristics['strengths'])}
        Yaş dönemi: {age_influence['phase']} - {age_influence['influence']}
        
        Bu bilgilere dayanarak detaylı bir druid falı ver. Şunları içersin:
        
        🌳 AĞAÇ FALİN
        - Bu ağacın kişiliğe etkisi
        - Yaşam yolunda rehberlik
        - Güçlü yönlerini nasıl kullanacağı
        - Zorlukları nasıl aşacağı
        - Gelecek dönem önerileri
        - Ağaç enerjisinden nasıl faydalanacağı
        
        Formatı: "🌳 {tree['symbol']} {tree['name']} Falın {tree['symbol']} 🌳" başlığı ile başla.
        Kelt geleneği ve druid bilgeliği tonunda yaz.
        Pozitif ve rehber edici ol.
        """
        
        response = model.generate_content(prompt)
        logger.info(f"AI fortune generated for tree: {tree['name']}")
        return response.text
        
    except Exception as e:
        logger.error(f"AI fortune generation error: {str(e)}")
        return generate_fallback_tree_fortune(tree, characteristics)

@app.post("/fortune")
async def generate_druid_fortune(
    request: Request,
    file: UploadFile = File(...),
    conversation_id: str = Form(None),
    fortune_type: str = Form("nature")
):
    """Yüklenen doğa fotoğrafını analiz edip seçilen fal türüne göre druid yorumu üretir."""
    
    # Validate file type
    allowed_types = [
        "image/jpeg", "image/jpg", "image/png", "image/gif", 
        "image/webp", "image/bmp", "image/tiff"
    ]
    if not file.content_type or file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail="Invalid file type. Please upload a nature image (JPEG, PNG, etc.)."
        )
    
    # Validate fortune type
    valid_types = ["nature", "moon", "elements", "animals"]
    if fortune_type not in valid_types:
        fortune_type = "nature"
    
    try:
        # Read and process image
        image_data = await file.read()
        image = PIL.Image.open(io.BytesIO(image_data))
        
        # Optimize image for cost efficiency
        optimized_image_bytes = await resize_image(image)
        
        # Get druid fortune analysis
        fortune_text = analyze_nature_image(optimized_image_bytes, fortune_type)
        
        # Get user and order info from middleware
        user = getattr(request.state, 'user', None)
        order = getattr(request.state, 'order', None)
        conversation = getattr(request.state, 'conversation', None)
        
        # Add messages to conversation if available
        conversation_id = conversation.get("id") if conversation else None
        auth_header = request.headers.get("authorization")
        token = auth_header[7:] if auth_header and auth_header.startswith('Bearer ') else None
                
        if conversation_id and token:
            try:
                logger.info(f"Adding druid messages to conversation: {conversation_id}")
                async with httpx.AsyncClient() as http_client:
                    headers = {"Authorization": f"Bearer {token}"}
                    
                    # Add user message
                    user_message = {
                        "conversation_id": conversation_id,
                        "message": f"🌳 Druid {fortune_type.title()} falı için doğa fotoğrafı gönderildi",
                        "sender": "user"
                    }
                    
                    await http_client.post(
                        "https://numina.polo-plus.com/api/messages",
                        headers=headers,
                        json=user_message,
                        timeout=5.0
                    )
                    
                    # Add assistant message
                    assistant_message = {
                        "conversation_id": conversation_id,
                        "message": fortune_text,
                        "sender": "assistant"
                    }
                    
                    await http_client.post(
                        "https://numina.polo-plus.com/api/messages",
                        headers=headers,
                        json=assistant_message,
                        timeout=5.0
                    )
                    
                    logger.info("Druid messages added successfully")
                    
            except Exception as e:
                logger.warning(f"Failed to add druid messages: {str(e)}")
        
        # Return druid fortune result
        result = {
            "fortune": fortune_text,
            "success": True,
            "fortune_type": fortune_type,
            "user_id": user.get("id") if user else None,
            "conversation_id": conversation_id,
            "order_id": order.get("id") if order else None
        }
        
        # Add druid-specific metadata
        if "toprak" in fortune_text.lower() or "earth" in fortune_text.lower():
            result["element"] = "earth"
        elif "su" in fortune_text.lower() or "water" in fortune_text.lower():
            result["element"] = "water"
        elif "ateş" in fortune_text.lower() or "fire" in fortune_text.lower():
            result["element"] = "fire"
        elif "hava" in fortune_text.lower() or "air" in fortune_text.lower():
            result["element"] = "air"
        else:
            result["element"] = "earth"  # Default
        
        # Extract totem animal if mentioned
        animals = ["kurt", "kartal", "ayı", "geyik", "kurt", "owl", "wolf", "eagle", "bear", "deer"]
        for animal in animals:
            if animal.lower() in fortune_text.lower():
                result["totem_animal"] = animal
                break
        else:
            result["totem_animal"] = "oak_tree"  # Default druid totem
        
        logger.info(f"Druid {fortune_type} fortune completed for user {user.get('id') if user else 'unknown'}")
        return result
        
    except Exception as e:
        logger.error(f"Druid fortune error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate druid fortune")

@app.post("/moon-phase")
async def get_moon_phase(request: Request):
    """Basitleştirilmiş ay fazı + (örnek) Kelt ağacı bilgisi döndürür."""
    try:
        from datetime import datetime
        import calendar
        
        now = datetime.now()
        
        # Simple moon phase calculation (approximate)
        # This is a simplified version - in production, use a proper astronomy library
        days_in_cycle = 29.5
        known_new_moon = datetime(2024, 1, 11)  # A known new moon date
        days_since = (now - known_new_moon).days
        cycle_position = (days_since % days_in_cycle) / days_in_cycle
        
        if cycle_position < 0.125:
            phase = "new_moon"
            phase_name = "Yeni Ay"
        elif cycle_position < 0.375:
            phase = "waxing_crescent"
            phase_name = "Büyüyen Hilal"
        elif cycle_position < 0.625:
            phase = "full_moon"
            phase_name = "Dolunay"
        else:
            phase = "waning_crescent"
            phase_name = "Küçülen Hilal"
        
        # Celtic tree calendar (simplified)
        month = now.month
        day = now.day
        
        celtic_trees = {
            (12, 24, 1, 20): "Huş Ağacı (Birch)",
            (1, 21, 2, 17): "Çilek Ağacı (Rowan)", 
            (2, 18, 3, 17): "Dişbudak (Ash)",
            (3, 18, 4, 14): "Alıç (Alder)",
            (4, 15, 5, 12): "Söğüt (Willow)",
            (5, 13, 6, 9): "Alıç (Hawthorn)",
            (6, 10, 7, 7): "Meşe (Oak)",
            (7, 8, 8, 4): "Kutsal Ağaç (Holly)",
            (8, 5, 9, 1): "Fındık (Hazel)",
            (9, 2, 9, 29): "Asma (Vine)",
            (9, 30, 10, 27): "Sarmaşık (Ivy)",
            (10, 28, 11, 24): "Kamış (Reed)",
            (11, 25, 12, 23): "Mürver (Elder)"
        }
        
        current_tree = "Meşe (Oak)"  # Default
        
        return {
            "moon_phase": phase,
            "moon_phase_name": phase_name,
            "celtic_tree": current_tree,
            "date": now.isoformat(),
            "druid_wisdom": f"🌙 {phase_name} döneminde doğa ile bağlantın güçlenir. {current_tree} ağacının enerjisi seninle."
        }
        
    except Exception as e:
        logger.error(f"Moon phase calculation error: {str(e)}")
        return {
            "moon_phase": "full_moon",
            "moon_phase_name": "Dolunay",
            "celtic_tree": "Meşe (Oak)",
            "druid_wisdom": "🌙 Druid bilgeliği her zaman seninle."
        }

if __name__ == "__main__":
    # Lokal geliştirme için çalıştırma bloğu
    logger.info("🌳 Starting Druid Fortune API server...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=9114,
        reload=False,  # Prod ortamına geçerken genelde False kalır; dev için True yapılabilir
        log_level="info"
    )
