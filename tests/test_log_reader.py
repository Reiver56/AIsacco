from env.log_reader import LineBuffer, parse_line

def test_line_buffer_returns_complete_lines():
    buf = LineBuffer()
    assert buf.feed("one\ntwo\n") == ["one", "two"]

def test_line_buffer_waits_for_the_end_of_a_line():
    buf = LineBuffer()
    assert buf.feed('{"frame": 1') == []
    assert buf.feed(', "x": 2}\n') == ['{"frame": 1, "x": 2}']