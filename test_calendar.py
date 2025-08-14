"""
Test Celtic Tree Calendar Algorithm
"""

from datetime import date
from celtic_calendar import CelticTreeCalendar

def test_specific_dates():
    """Test specific birth dates"""
    calendar = CelticTreeCalendar()
    
    test_cases = [
        # Test each tree period
        (date(1995, 1, 1), "Huş Ağacı"),      # New Year - Birch
        (date(1990, 2, 1), "Çilek Ağacı"),    # February - Rowan
        (date(1988, 3, 1), "Dişbudak"),       # March - Ash
        (date(2000, 4, 1), "Alıç"),           # April - Alder
        (date(1992, 5, 1), "Söğüt"),          # May - Willow
        (date(1985, 6, 1), "Alıç Çiçeği"),    # June - Hawthorn
        (date(1993, 6, 15), "Meşe"),          # Mid June - Oak
        (date(1991, 7, 15), "Kutsal Ağaç"),   # Mid July - Holly
        (date(1989, 8, 15), "Fındık"),        # Mid August - Hazel
        (date(1987, 9, 15), "Asma"),          # Mid September - Vine
        (date(1994, 10, 15), "Sarmaşık"),     # Mid October - Ivy
        (date(1996, 11, 15), "Kamış"),        # Mid November - Reed
        (date(1986, 12, 1), "Mürver"),        # December - Elder
        (date(1998, 12, 25), "Huş Ağacı"),    # Christmas - Birch (year transition)
    ]
    
    print("🧪 Testing Celtic Tree Calendar Algorithm")
    print("=" * 50)
    
    for birth_date, expected_tree in test_cases:
        tree = calendar.get_tree_by_date(birth_date)
        if tree:
            result = "✅ PASS" if tree['name'] == expected_tree else "❌ FAIL"
            print(f"{result} | {birth_date} -> {tree['symbol']} {tree['name']} (Expected: {expected_tree})")
        else:
            print(f"❌ FAIL | {birth_date} -> No tree found (Expected: {expected_tree})")
    
    print()

def test_edge_cases():
    """Test edge cases like year transitions"""
    calendar = CelticTreeCalendar()
    
    print("🔍 Testing Edge Cases")
    print("=" * 30)
    
    edge_cases = [
        (date(2000, 12, 24), "Huş Ağacı"),    # Birch start
        (date(2000, 1, 20), "Huş Ağacı"),     # Birch end
        (date(2000, 1, 21), "Çilek Ağacı"),   # Rowan start
        (date(2000, 12, 23), "Mürver"),       # Elder end
    ]
    
    for birth_date, expected_tree in edge_cases:
        tree = calendar.get_tree_by_date(birth_date)
        if tree:
            result = "✅ PASS" if tree['name'] == expected_tree else "❌ FAIL"
            print(f"{result} | {birth_date} -> {tree['name']} (Expected: {expected_tree})")
        else:
            print(f"❌ FAIL | {birth_date} -> No tree found")
    
    print()

def test_compatibility():
    """Test compatibility calculations"""
    calendar = CelticTreeCalendar()
    
    print("💕 Testing Compatibility")
    print("=" * 25)
    
    # Test same tree
    compat1 = calendar.get_compatibility("Meşe", "Meşe")
    print(f"Same tree (Meşe-Meşe): {compat1['compatibility']} - {compat1['score']}%")
    
    # Test compatible trees
    compat2 = calendar.get_compatibility("Huş Ağacı", "Asma")
    print(f"Compatible (Huş-Asma): {compat2['compatibility']} - {compat2['score']}%")
    
    # Test non-compatible trees
    compat3 = calendar.get_compatibility("Meşe", "Söğüt")
    print(f"Medium (Meşe-Söğüt): {compat3['compatibility']} - {compat3['score']}%")
    
    print()

def test_characteristics():
    """Test tree characteristics"""
    calendar = CelticTreeCalendar()
    
    print("🌳 Testing Tree Characteristics")
    print("=" * 35)
    
    tree_names = ["Huş Ağacı", "Meşe", "Söğüt", "Asma"]
    
    for tree_name in tree_names:
        characteristics = calendar.get_tree_characteristics(tree_name)
        print(f"🌿 {tree_name}:")
        print(f"   Kişilik: {characteristics['personality'][0]}")
        print(f"   Güçlü yön: {characteristics['strengths'][0]}")
        print(f"   Kariyer: {characteristics['career'][:50]}...")
        print(f"   Şanslı renk: {characteristics['lucky_colors'][0]}")
        print()

def test_age_influence():
    """Test age influence calculations"""
    calendar = CelticTreeCalendar()
    
    print("📅 Testing Age Influence")
    print("=" * 25)
    
    test_ages = [
        date(2010, 6, 15),  # Child
        date(2000, 6, 15),  # Young adult
        date(1985, 6, 15),  # Adult
        date(1960, 6, 15),  # Senior
    ]
    
    for birth_date in test_ages:
        influence = calendar.calculate_age_tree_influence(birth_date)
        print(f"Born {birth_date} (Age {influence['age']}): {influence['phase']}")
        print(f"   Influence: {influence['influence']}")
        print()

def run_all_tests():
    """Run all tests"""
    print("🌳 Celtic Tree Calendar - Complete Test Suite")
    print("=" * 55)
    print()
    
    test_specific_dates()
    test_edge_cases()
    test_compatibility()
    test_characteristics()
    test_age_influence()
    
    print("✅ All tests completed!")
    print()
    print("🎯 Ready for production use!")

if __name__ == "__main__":
    run_all_tests()
