"""Example Python rule: a critical card must list at least one test.

Python rules run in CI with the same rights as your tests: review them like code.
"""
from aivibes import Finding, rule


@rule("tests-pour-critique", "Une fiche critique doit lister au moins un test")
def check(card, ctx):
    if card.get("criticality") == "critical" and not card.get("tests"):
        yield Finding.error("fiche critique sans test")
