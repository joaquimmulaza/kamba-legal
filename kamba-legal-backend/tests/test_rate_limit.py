from rate_limit import RateLimiter


def test_permite_ate_ao_limite_e_depois_bloqueia():
    limiter = RateLimiter(max_requests=3, window_seconds=60)
    assert [limiter.check("ip", now=t) for t in (0, 1, 2)] == [0, 0, 0]
    assert limiter.check("ip", now=3) == 57


def test_volta_a_permitir_quando_a_janela_passa():
    limiter = RateLimiter(max_requests=1, window_seconds=10)
    assert limiter.check("ip", now=0) == 0
    assert limiter.check("ip", now=5) > 0
    assert limiter.check("ip", now=10.5) == 0


def test_ips_diferentes_tem_contadores_separados():
    limiter = RateLimiter(max_requests=1, window_seconds=60)
    assert limiter.check("a", now=0) == 0
    assert limiter.check("b", now=0) == 0
    assert limiter.check("a", now=1) > 0


def test_nao_cresce_sem_limite_de_memoria():
    limiter = RateLimiter(max_requests=1, window_seconds=1, max_keys=100)
    for i in range(1000):
        limiter.check(f"ip-{i}", now=i)
    assert len(limiter._hits) <= 100
