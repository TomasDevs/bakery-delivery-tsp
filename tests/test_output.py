from tsp.output import km, pct


def test_km_rounds_half_up():
    assert km(46643) == "46,64 km"
    assert km(66005) == "66,01 km"
    assert km(91183) == "91,18 km"
    assert km(500) == "0,50 km"


def test_pct_uses_decimal_comma():
    assert pct(5.3888) == "5,39 %"
