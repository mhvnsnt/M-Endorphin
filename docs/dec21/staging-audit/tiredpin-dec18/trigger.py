#!/usr/bin/env python3
"""TIRED vs PIN trigger rule (owner correction, Dec 18 21:48 CST).

Tired animations only trigger when you DON'T pin, unless a tired-pin
animation is attached. A normal pin is never a tired animation.

Branch selection is OUR system (retail condition fields are not held;
see VARIANT_SYSTEM.md). Branch *labels* come from measured geometry
(audit.py / TIRED_PIN_GATE.md), never from both-down end state alone.
"""
TIRED_STAMINA_MAX = 0.35  # attacker stamina fraction at/below which tired may trigger

def select_branch(pin_input, stamina, available, tired_stamina_max=TIRED_STAMINA_MAX):
    """available: iterable of branch labels held for this move, subset of
    {'fresh','tired','pin','tired_pin','get_up','reversal'}.
    Returns (branch, reason)."""
    avail = set(available)
    low = stamina <= tired_stamina_max
    if pin_input:
        if low and 'tired_pin' in avail:
            return 'tired_pin', 'pin input + low stamina + tired-pin branch attached'
        if 'pin' in avail:
            return 'pin', 'pin input -> pin branch (tired never triggers on pin)'
        return 'fresh', 'pin input but no pin branch held; tired NOT substituted'
    if low and 'tired' in avail:
        return 'tired', 'no pin + low stamina -> tired lay-out branch'
    if low:
        return 'fresh', 'low stamina but no tired branch authored; pin branch NOT relabelled tired'
    return 'fresh', 'no pin + stamina above tired threshold'

def label_allowed(claimed, measured_class):
    """Gate: a branch may only be labelled tired / tired-pin on measured evidence."""
    if claimed == 'tired':
        return measured_class == 'TRUE-TIRED'
    if claimed == 'tired_pin':
        return measured_class == 'TIRED-PIN'
    if claimed == 'pin':
        return measured_class in ('NORMAL-PIN-COVER', 'TIRED-PIN')
    return True

if __name__ == '__main__':
    cases = [
        # (pin, stamina, available, expected)
        (True,  0.9, ['fresh','tired','pin'],            'pin'),       # pin beats tired
        (True,  0.1, ['fresh','tired','pin'],            'pin'),       # low stamina + pin = normal pin, NOT tired
        (True,  0.1, ['fresh','tired','pin','tired_pin'],'tired_pin'), # tired-pin attached
        (True,  0.9, ['fresh','pin','tired_pin'],        'pin'),       # fresh stamina: normal pin
        (False, 0.1, ['fresh','tired','pin'],            'tired'),     # no pin + low = tired
        (False, 0.9, ['fresh','tired','pin'],            'fresh'),
        (False, 0.1, ['fresh','pin'],                    'fresh'),     # no tired authored: never relabel pin
        (True,  0.1, ['fresh','tired'],                  'fresh'),     # no pin held: tired not substituted
        (False, TIRED_STAMINA_MAX, ['fresh','tired'],    'tired'),     # threshold inclusive
    ]
    for pin, stam, avail, exp in cases:
        got, why = select_branch(pin, stam, avail)
        assert got == exp, (pin, stam, avail, got, exp)
        print(f"pin={pin} stamina={stam} avail={avail} -> {got} ({why})")
    assert label_allowed('tired', 'TRUE-TIRED')
    assert not label_allowed('tired', 'NORMAL-PIN-COVER')   # Slapjack case
    assert not label_allowed('tired', 'AMBIGUOUS')
    assert label_allowed('tired_pin', 'TIRED-PIN')
    assert not label_allowed('tired_pin', 'NORMAL-PIN-COVER')
    print('ALL TRIGGER TESTS PASS')
