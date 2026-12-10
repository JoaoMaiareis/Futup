from datetime import datetime, timedelta
from unittest.mock import patch

from core import clima


def test_api_fora_do_ar_fica_sem_previsao():
    amanha = datetime.now() + timedelta(days=1)
    with patch("urllib.request.urlopen", side_effect=OSError("sem internet")):
        assert clima.buscar_previsao(-15.78, -47.88, amanha, 90) is None


def test_data_muito_longe_fica_sem_previsao():
    daqui_60_dias = datetime.now() + timedelta(days=60)
    assert clima.buscar_previsao(-15.78, -47.88, daqui_60_dias, 90) is None
