"""pipelines/economy/imf_fetch.py: parsing the IMF SDMX XML into DataMapper units."""
from pipelines.economy import imf_fetch as F

XML = ('<DataSet PUBLICATION_DATE="2026-10-13T02:00:00Z">'
       '<Series COUNTRY="MAC" INDICATOR="GGXWDG_NGDP" SCALE="0"/>'
       '<Series COUNTRY="MDV" INDICATOR="GGXWDG_NGDP" SCALE="0"><Obs TIME_PERIOD="2024" OBS_VALUE="72.236"/></Series>'
       '<Series COUNTRY="KOS" INDICATOR="GGXWDG_NGDP" SCALE="0"><Obs TIME_PERIOD="2024" OBS_VALUE="17.04"/><Obs TIME_PERIOD="2025" OBS_VALUE="NaN"/></Series>'
       '</DataSet>')


def test_empty_series_takes_no_other_countrys_data():
    vals, rel = F.parse(XML, 'GGXWDG_NGDP')
    assert 'MAC' not in vals
    assert vals['MDV'] == {'2024': 72.2}
    assert vals['UVK'] == {'2024': 17.0}  # Kosovo under the code econ_build.py asks for
    assert rel == '2026-10-13'


def test_scale_and_amount_precision():
    x = '<Series COUNTRY="USA" INDICATOR="NGDPD" SCALE="9"><Obs TIME_PERIOD="2028" OBS_VALUE="35877137936000"/></Series>'
    assert F.parse(x, 'NGDPD')[0] == {'USA': {'2028': 35877.138}}
    assert F.parse(x, 'LP')[0] == {}  # another indicator's series is ignored


def test_rounds_half_up():
    x = '<Series COUNTRY="USA" INDICATOR="LUR" SCALE="0"><Obs TIME_PERIOD="2020" OBS_VALUE="5.35"/><Obs TIME_PERIOD="2021" OBS_VALUE="4.25"/></Series>'
    assert F.parse(x, 'LUR')[0] == {'USA': {'2020': 5.4, '2021': 4.3}}
