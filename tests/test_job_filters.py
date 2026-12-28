def is_india(location):
    return 'india' in location.lower() or 'bengaluru' in location.lower()

def test_india_detection():
    assert is_india('Bengaluru, India')
    assert not is_india('Berlin, Germany')
