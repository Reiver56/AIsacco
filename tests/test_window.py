def test_window_imports_without_windows():
    # window.py loads the Windows library only inside its functions,
    # so the file can be imported on Linux (the CI) too.
    import env.window as window

    assert window.GAME_TITLE == "Binding of Isaac"
