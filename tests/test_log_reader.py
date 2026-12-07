from env.log_reader import LineBuffer, is_event


def test_line_buffer_returns_complete_lines():
    buf = LineBuffer()
    assert buf.feed("one\ntwo\n") == ["one", "two"]


def test_line_buffer_waits_for_the_end_of_a_line():
    buf = LineBuffer()
    assert buf.feed('{"frame": 1') == []
    assert buf.feed(', "x": 2}\n') == ['{"frame": 1, "x": 2}']

def test_is_event_tells_events_from_states():
    event = {"event": "game_started", "continued": False, "seed": "ABCD EFGH"}
    state = {"frame": 3, "player": {"x": 320, "y": 380}}
    assert is_event(event)
    assert not is_event(state)
