from mp3trackbuilder.core import application


class FakeApplication:
    def __init__(self, arguments):
        self.arguments = arguments
        self.exec_called = False

    def exec(self):
        self.exec_called = True
        return 17


class FakeWindow:
    def __init__(self):
        self.show_called = False

    def show(self):
        self.show_called = True


def test_run_application_creates_shows_and_runs_window(monkeypatch):
    created_applications = []
    window = FakeWindow()

    def application_factory(arguments):
        app = FakeApplication(arguments)
        created_applications.append(app)
        return app

    monkeypatch.setattr(application, "QApplication", application_factory)

    result = application.run_application(lambda: window)

    assert result == 17
    assert len(created_applications) == 1
    assert created_applications[0].arguments == []
    assert created_applications[0].exec_called
    assert window.show_called
