"""Atlas Desktop, an independent client for WhatsApp Web."""

import sys
import re
from pathlib import Path
from PyQt6.QtCore import Qt, QUrl, QSettings, QStandardPaths, QLockFile, QTimer, QElapsedTimer
from PyQt6.QtGui import QIcon, QFontDatabase, QDesktopServices
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QStackedWidget,
    QLabel,
    QMessageBox,
)
from PyQt6.QtWebEngineCore import (
    QWebEngineDownloadRequest,
    QWebEnginePage,
    QWebEngineProfile,
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from sidebar import Sidebar
from settings import Settings, read_int
from atlas_nebula import apply_nebula, style_settings

ASSETS = Path(__file__).resolve().parent
VERSION = "0.8.1-beta.1"
MEDIA_DEVICES = {
    "MediaAudioCapture": "microphone",
    "MediaVideoCapture": "camera",
    "MediaAudioVideoCapture": "microphone and camera",
}


def is_whatsapp(url):
    return (
        url.scheme() == "https"
        and url.host() == "web.whatsapp.com"
        and url.port(443) == 443
    )


def open_externally(url):
    if url.scheme() in ("http", "https", "mailto"):
        QDesktopServices.openUrl(url)


class ChatPage(QWebEnginePage):
    def __init__(self, profile, parent):
        super().__init__(profile, parent)
        self.newWindowRequested.connect(self.open_new_window)
        if hasattr(self, "permissionRequested"):
            self.permissionRequested.connect(self.answer_permission)
        else:
            self.featurePermissionRequested.connect(self.answer_feature)

    def open_new_window(self, request):
        if request.isUserInitiated():
            open_externally(request.requestedUrl())

    def allows_media(self, origin, device):
        if not is_whatsapp(origin):
            return False
        answer = QMessageBox.question(
            self.parent().window(), "Atlas", f"Allow WhatsApp to use your {device}?"
        )
        return answer == QMessageBox.StandardButton.Yes

    def answer_permission(self, permission):
        device = MEDIA_DEVICES.get(permission.permissionType().name)
        if device is None:
            return
        if self.allows_media(permission.origin(), device):
            permission.grant()
        else:
            permission.deny()
            permission.reset()

    def answer_feature(self, origin, feature):
        device = MEDIA_DEVICES.get(feature.name)
        if device is None:
            return
        policy = QWebEnginePage.PermissionPolicy
        allowed = self.allows_media(origin, device)
        self.setFeaturePermission(
            origin,
            feature,
            policy.PermissionGrantedByUser if allowed else policy.PermissionDeniedByUser,
        )

    def acceptNavigationRequest(self, url, kind, main_frame):
        if not main_frame:
            return True
        if is_whatsapp(url):
            return True
        if kind == QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
            open_externally(url)
        return url.toString() == "about:blank"


class Atlas(QMainWindow):
    def __init__(self, profile, offline=False):
        super().__init__()
        self.setWindowTitle("Atlas — Unofficial WhatsApp client")
        self.resize(1280, 800)
        self.setMinimumSize(800, 500)
        self.prefs = QSettings()
        self.zoom = read_int(self.prefs, "zoom", 100, 50, 200)
        self.always_on_top = self.prefs.value("always_on_top", False, type=bool)
        self.profile = profile
        self.browser = QWebEngineView(self)
        self.page = ChatPage(profile, self.browser)
        self.browser.setPage(self.page)
        self.last_crash = QElapsedTimer()
        self.page.renderProcessTerminated.connect(self.recover)
        profile.downloadRequested.connect(self.save_download)
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.stack = QStackedWidget()
        self.stack.addWidget(self.browser)
        self.stack.addWidget(QLabel())
        self.stack.setCurrentIndex(int(self.prefs.value("privacy", False, type=bool)))
        self.sidebar = Sidebar(self)
        layout.addWidget(self.sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(container)
        self.browser.setZoomFactor(self.zoom / 100)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self.always_on_top)
        apply_nebula(self)
        self.browser.setUrl(
            QUrl("about:blank" if offline else "https://web.whatsapp.com/")
        )

    def recover(self, status, code):
        if status == QWebEnginePage.RenderProcessTerminationStatus.NormalTerminationStatus:
            return
        repeated = self.last_crash.isValid() and self.last_crash.elapsed() < 30000
        self.last_crash.start()
        if repeated:
            QMessageBox.warning(
                self, "Atlas", "WhatsApp keeps crashing. Use Reload to try again."
            )
        else:
            QTimer.singleShot(500, self.browser.reload)

    def save_download(self, download):
        suggested = Path(download.downloadDirectory()) / download.downloadFileName()
        target, _ = QFileDialog.getSaveFileName(self, "Save file", str(suggested))
        if not target:
            download.cancel()
            return
        target = Path(target)
        download.setDownloadDirectory(str(target.parent))
        download.setDownloadFileName(target.name)
        download.stateChanged.connect(self.report_download)
        download.accept()

    def report_download(self, state):
        states = QWebEngineDownloadRequest.DownloadState
        if state in (states.DownloadInterrupted, states.DownloadCancelled):
            name = self.sender().downloadFileName()
            QMessageBox.warning(self, "Atlas", f"{name} could not be saved.")

    def show_whatsapp(self):
        self.stack.setCurrentIndex(0)

    def toggle_privacy(self):
        self.stack.setCurrentIndex(1 - self.stack.currentIndex())

    def set_zoom(self, value):
        self.zoom = max(50, min(200, value))
        self.browser.setZoomFactor(self.zoom / 100)
        self.prefs.setValue("zoom", self.zoom)

    def zoom_in(self):
        self.set_zoom(self.zoom + 10)

    def zoom_out(self):
        self.set_zoom(self.zoom - 10)

    def set_always_on_top(self, enabled):
        self.always_on_top = enabled
        self.prefs.setValue("always_on_top", enabled)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, enabled)
        self.show()

    def open_settings(self):
        dialog = Settings(self)
        style_settings(dialog)
        dialog.exec()


def run():
    app = QApplication(sys.argv)
    app.setOrganizationName("AtlasDesktop")
    app.setApplicationName("AtlasBeta")
    app.setDesktopFileName("atlas-beta")
    app.setApplicationVersion(VERSION)
    app.setWindowIcon(QIcon(str(ASSETS / "atlas.png")))
    for font in ASSETS.glob("Inter*.ttf"):
        QFontDatabase.addApplicationFont(str(font))
    folder = Path(
        QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppLocalDataLocation
        )
    )
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = QLockFile(str(folder / "atlas.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        QMessageBox.warning(
            None, "Atlas", "The beta profile is already open or unavailable."
        )
        return 1
    profile = QWebEngineProfile("AtlasBeta", app)
    profile.setPersistentStoragePath(str(folder / "profile"))
    profile.setPersistentCookiesPolicy(
        QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies
    )
    profile.setHttpUserAgent(re.sub(r"QtWebEngine/\S+\s*", "", profile.httpUserAgent()))
    window = Atlas(profile)
    window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(run())
