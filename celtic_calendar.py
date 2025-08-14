"""
Celtic Tree Calendar - Kelt Ağaç Takvimi
Doğum tarihine göre ağaç türü ve kişilik özelliklerini belirleyen algoritma
"""

from datetime import datetime, date
from typing import Dict, List, Tuple, Optional
import calendar


class CelticTreeCalendar:
    """Kelt Ağaç Takvimi sınıfı"""
    
    def __init__(self):
        # Kelt ağaç dönemleri (ay-gün formatında)
        self.tree_periods = [
            {
                "name": "Huş Ağacı",
                "english_name": "Birch",
                "symbol": "🌿",
                "start": (12, 24),
                "end": (1, 20),
                "element": "Hava",
                "meaning": "Yeni Başlangıçlar"
            },
            {
                "name": "Çilek Ağacı", 
                "english_name": "Rowan",
                "symbol": "🍃",
                "start": (1, 21),
                "end": (2, 17),
                "element": "Ateş",
                "meaning": "Koruma ve Sezgi"
            },
            {
                "name": "Dişbudak",
                "english_name": "Ash", 
                "symbol": "🌱",
                "start": (2, 18),
                "end": (3, 17),
                "element": "Su",
                "meaning": "Bağlantı ve Güç"
            },
            {
                "name": "Alıç",
                "english_name": "Alder",
                "symbol": "🌲",
                "start": (3, 18),
                "end": (4, 14),
                "element": "Ateş",
                "meaning": "Cesaret ve Kararlılık"
            },
            {
                "name": "Söğüt",
                "english_name": "Willow",
                "symbol": "🌾",
                "start": (4, 15),
                "end": (5, 12),
                "element": "Su",
                "meaning": "Sezgi ve Duygular"
            },
            {
                "name": "Alıç Çiçeği",
                "english_name": "Hawthorn",
                "symbol": "🌸",
                "start": (5, 13),
                "end": (6, 9),
                "element": "Ateş",
                "meaning": "Aşk ve Bereket"
            },
            {
                "name": "Meşe",
                "english_name": "Oak",
                "symbol": "🌳",
                "start": (6, 10),
                "end": (7, 7),
                "element": "Ateş",
                "meaning": "Güç ve Dayanıklılık"
            },
            {
                "name": "Kutsal Ağaç",
                "english_name": "Holly",
                "symbol": "🌿",
                "start": (7, 8),
                "end": (8, 4),
                "element": "Ateş",
                "meaning": "Koruma ve Denge"
            },
            {
                "name": "Fındık",
                "english_name": "Hazel",
                "symbol": "🌰",
                "start": (8, 5),
                "end": (9, 1),
                "element": "Hava",
                "meaning": "Bilgelik ve Sezgi"
            },
            {
                "name": "Asma",
                "english_name": "Vine", 
                "symbol": "🍇",
                "start": (9, 2),
                "end": (9, 29),
                "element": "Su",
                "meaning": "Denge ve Uyum"
            },
            {
                "name": "Sarmaşık",
                "english_name": "Ivy",
                "symbol": "🍀",
                "start": (9, 30),
                "end": (10, 27),
                "element": "Su",
                "meaning": "Sadakat ve Bağlılık"
            },
            {
                "name": "Kamış",
                "english_name": "Reed",
                "symbol": "🌾",
                "start": (10, 28),
                "end": (11, 24),
                "element": "Su",
                "meaning": "Esneklik ve Uyum"
            },
            {
                "name": "Mürver",
                "english_name": "Elder",
                "symbol": "🌿",
                "start": (11, 25),
                "end": (12, 23),
                "element": "Su",
                "meaning": "Yeniden Doğuş ve Dönüşüm"
            }
        ]
    
    def get_tree_by_date(self, birth_date: date) -> Optional[Dict]:
        """Doğum tarihine göre ağaç türünü bulur"""
        month = birth_date.month
        day = birth_date.day
        
        for tree in self.tree_periods:
            start_month, start_day = tree["start"]
            end_month, end_day = tree["end"]
            
            # Normal durum (aynı yıl içinde)
            if start_month <= end_month:
                if (month == start_month and day >= start_day) or \
                   (start_month < month < end_month) or \
                   (month == end_month and day <= end_day):
                    return tree
            
            # Yıl değişimi durumu (Aralık-Ocak gibi)
            else:
                if (month == start_month and day >= start_day) or \
                   (month > start_month) or \
                   (month < end_month) or \
                   (month == end_month and day <= end_day):
                    return tree
        
        return None
    
    def get_compatibility(self, tree1: str, tree2: str) -> Dict:
        """İki ağaç türü arasındaki uyumluluğu hesaplar"""
        compatibility_matrix = {
            "Huş Ağacı": ["Asma", "Fındık", "Dişbudak"],
            "Çilek Ağacı": ["Söğüt", "Alıç Çiçeği", "Meşe"],
            "Dişbudak": ["Huş Ağacı", "Kamış", "Sarmaşık"],
            "Alıç": ["Meşe", "Kutsal Ağaç", "Fındık"],
            "Söğüt": ["Çilek Ağacı", "Asma", "Mürver"],
            "Alıç Çiçeği": ["Çilek Ağacı", "Meşe", "Alıç"],
            "Meşe": ["Alıç", "Alıç Çiçeği", "Kutsal Ağaç"],
            "Kutsal Ağaç": ["Meşe", "Alıç", "Fındık"],
            "Fındık": ["Huş Ağacı", "Kutsal Ağaç", "Alıç"],
            "Asma": ["Huş Ağacı", "Söğüt", "Sarmaşık"],
            "Sarmaşık": ["Dişbudak", "Asma", "Kamış"],
            "Kamış": ["Dişbudak", "Sarmaşık", "Mürver"],
            "Mürver": ["Söğüt", "Kamış", "Huş Ağacı"]
        }
        
        compatible_trees = compatibility_matrix.get(tree1, [])
        
        if tree2 in compatible_trees:
            return {
                "compatibility": "high",
                "score": 85,
                "description": f"{tree1} ve {tree2} yüksek uyumluluğa sahip."
            }
        elif tree1 == tree2:
            return {
                "compatibility": "perfect",
                "score": 100,
                "description": f"Aynı ağaç türü - mükemmel anlayış."
            }
        else:
            return {
                "compatibility": "medium",
                "score": 65,
                "description": f"{tree1} ve {tree2} orta düzey uyumluluğa sahip."
            }
    
    def get_tree_characteristics(self, tree_name: str) -> Dict:
        """Ağaç özelliklerini getirir"""
        characteristics = {
            "Huş Ağacı": {
                "personality": [
                    "Yenilikçi ve yaratıcı",
                    "Liderlik vasfı güçlü", 
                    "Cesur ve kararlı",
                    "Bağımsızlık seven"
                ],
                "strengths": [
                    "Hızlı uyum sağlama",
                    "Problem çözme yeteneği",
                    "İletişim becerileri",
                    "Motivasyon verme"
                ],
                "challenges": [
                    "Sabırsızlık",
                    "Aşırı eleştirel olma",
                    "Detaylara odaklanamama"
                ],
                "career": "Liderlik, yönetim, girişimcilik, sanat",
                "love": "Tutkulu ve sadık, bağımsızlığına değer verir",
                "health": "Stres yönetimi önemli, aktif yaşam tarzı",
                "lucky_colors": ["Beyaz", "Gümüş", "Mor"],
                "lucky_numbers": [1, 7, 10]
            },
            "Çilek Ağacı": {
                "personality": [
                    "Koruyucu ve destekleyici",
                    "Güçlü sezgiler",
                    "Duygusal zeka yüksek",
                    "Adaletli ve dürüst"
                ],
                "strengths": [
                    "Empati kurma",
                    "Başkalarını motive etme", 
                    "Sezgisel karar verme",
                    "Koruma güdüsü"
                ],
                "challenges": [
                    "Aşırı korumacı olma",
                    "Duygusal kararsızlık",
                    "Kendini ihmal etme"
                ],
                "career": "Eğitim, sağlık, danışmanlık, sosyal hizmet",
                "love": "Derin bağlar kurar, aile odaklı",
                "health": "Duygusal sağlık önemli, düzenli egzersiz",
                "lucky_colors": ["Kırmızı", "Turuncu", "Altın"],
                "lucky_numbers": [2, 6, 9]
            },
            "Dişbudak": {
                "personality": [
                    "Güçlü ve dayanıklı",
                    "Bağlantı kurucu",
                    "Bilge ve deneyimli",
                    "Dengeleyici rol"
                ],
                "strengths": [
                    "Liderlik yetenekleri",
                    "Uzun vadeli düşünme",
                    "Güvenilirlik",
                    "Danışmanlık verme"
                ],
                "challenges": [
                    "Esnek olmama",
                    "Aşırı sorumluluk alma",
                    "Değişime direnç"
                ],
                "career": "Yönetim, hukuk, akademik, danışmanlık",
                "love": "Uzun süreli ilişkiler, sadakat önemli",
                "health": "Kas-iskelet sistemi, düzenli hareket",
                "lucky_colors": ["Yeşil", "Kahverengi", "Gri"],
                "lucky_numbers": [3, 5, 8]
            },
            # Diğer ağaçlar için benzer yapı...
            "Meşe": {
                "personality": [
                    "Güçlü lider",
                    "Dayanıklı ve kararlı",
                    "Koruyucu ve destekleyici",
                    "Gelenek ve değer odaklı"
                ],
                "strengths": [
                    "Doğal liderlik",
                    "Güvenilirlik",
                    "Kararlılık",
                    "Koruma güdüsü"
                ],
                "challenges": [
                    "İnatçılık",
                    "Değişime kapalı olma",
                    "Aşırı sorumluluk alma"
                ],
                "career": "Yönetim, hukuk, güvenlik, eğitim",
                "love": "Sadık ve güvenilir partner, aile odaklı",
                "health": "Kalp sağlığı, düzenli egzersiz önemli",
                "lucky_colors": ["Kahverengi", "Altın", "Yeşil"],
                "lucky_numbers": [4, 6, 11]
            }
        }
        
        return characteristics.get(tree_name, {
            "personality": ["Benzersiz ve özel"],
            "strengths": ["Kendi yolunu çizme"],
            "challenges": ["Kendini keşfetme"],
            "career": "Kendi yeteneğine uygun alanlar",
            "love": "Anlayışlı ve sabırlı partner",
            "health": "Genel sağlık tavsiyelerini takip",
            "lucky_colors": ["Yeşil"],
            "lucky_numbers": [7]
        })
    
    def calculate_age_tree_influence(self, birth_date: date) -> Dict:
        """Yaşa göre ağaç etkisini hesaplar"""
        today = date.today()
        age = today.year - birth_date.year
        
        # Yaş dönemlerine göre etki
        if age < 18:
            phase = "Büyüme Dönemi"
            influence = "Ağacınızın koruma ve büyüme enerjisi güçlü"
        elif age < 30:
            phase = "Keşif Dönemi" 
            influence = "Ağacınızın yaratıcı ve cesaret verici gücü ön planda"
        elif age < 50:
            phase = "Olgunluk Dönemi"
            influence = "Ağacınızın bilgelik ve denge enerjisi aktif"
        else:
            phase = "Bilgelik Dönemi"
            influence = "Ağacınızın rehberlik ve öğretmen gücü zirvede"
        
        return {
            "age": age,
            "phase": phase,
            "influence": influence
        }


def test_celtic_calendar():
    """Test fonksiyonu"""
    calendar = CelticTreeCalendar()
    
    # Test tarihleri
    test_dates = [
        date(1995, 6, 15),  # Meşe
        date(1990, 1, 25),  # Çilek Ağacı
        date(1988, 12, 25), # Huş Ağacı
        date(2000, 9, 15),  # Asma
    ]
    
    for test_date in test_dates:
        tree = calendar.get_tree_by_date(test_date)
        if tree:
            print(f"📅 {test_date} -> {tree['symbol']} {tree['name']} ({tree['english_name']})")
            characteristics = calendar.get_tree_characteristics(tree['name'])
            print(f"   Kişilik: {characteristics['personality'][0]}")
            print(f"   Güçlü yön: {characteristics['strengths'][0]}")
            print(f"   Şanslı renk: {characteristics['lucky_colors'][0]}")
            print()


if __name__ == "__main__":
    test_celtic_calendar()
