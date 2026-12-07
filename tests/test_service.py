from naas.service import NoService


def test_bundled_reasons_are_loaded():
    service = NoService()

    assert len(service.reasons) == 1055
