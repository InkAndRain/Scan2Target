"""Scanner inventory must support native SANE and AirScan devices."""
from types import SimpleNamespace


def test_health_includes_sane_devices_without_losing_airscan(monkeypatch):
    from core.scanning import health

    network_uri = "airscan:escl:office:http://scanner.local/eSCL/"
    usb_uri = "fujitsu:ScanSnap iX500:12953"
    monkeypatch.setattr(health.ScannerManager, "list_devices", lambda self: [{"id": network_uri}])

    def list_sane_devices(command, **kwargs):
        assert command == ["scanimage", "--formatted-device-list=%d%n"]
        return SimpleNamespace(returncode=0, stdout=f"{usb_uri}\n")

    monkeypatch.setattr(health.subprocess, "run", list_sane_devices)

    assert health.ScannerHealthMonitor._available_scanner_uris({network_uri, usb_uri}) == {
        network_uri,
        usb_uri,
    }
