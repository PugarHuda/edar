"""Run: python test_badai.py"""
import badai as B, langit as L
assert B.stormy(L.sec('20260120T120000')) and B.stormy(L.sec('20260704T010000')) and not B.stormy(L.sec('20260123T000000'))
day = lambda s: L.sec(s + 'T000000'); s = lambda d: B.season(day(d), 270., 420.)
assert s('20261201') == 334. and s('20260119') == 18 + 365 and s('20260704') == 270. and s('20260301') == 420.       # the date itself, a year later, nearest end, nearest end
print('ok')
