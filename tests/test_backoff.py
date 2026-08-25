from app.client.backoff import backoff_delay
def test_exponential_and_cap():
    assert [backoff_delay(i,1,10,False) for i in range(1,5)] == [1,2,4,8]
    assert backoff_delay(10,1,10,False) == 10
def test_jitter_range():
    value=backoff_delay(3,1,20,True)
    assert 3.2 <= value <= 4.8
