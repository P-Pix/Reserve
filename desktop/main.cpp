#include <QApplication>
#include <QMessageBox>
#include <QUrl>
#include <QWebEngineView>

int main(int argc, char** argv) {
    QApplication app(argc, argv);
    const QUrl url(argc > 1 ? QString::fromUtf8(argv[1]) : QStringLiteral("http://127.0.0.1:8000"));
    const bool local = url.scheme() == QStringLiteral("http") &&
        (url.host() == QStringLiteral("127.0.0.1") || url.host() == QStringLiteral("localhost"));
    if (!url.isValid() || url.host().isEmpty() ||
        (!local && url.scheme() != QStringLiteral("https")) ||
        !url.userName().isEmpty() || !url.password().isEmpty()) {
        QMessageBox::critical(nullptr, "Reserve", "Use an HTTPS instance or the local demo URL.");
        return 1;
    }
    QWebEngineView window;
    window.setWindowTitle("Reserve");
    window.resize(1150, 800);
    window.load(url);
    window.show();
    return app.exec();
}
