"""Ontology & scenarios chapter shared by the enterprise walkthroughs (mfg_fe, mfg_o2c, mfg_p2p, mfg_wce).

Six beats on the app's Ontology & scenarios pages: the governed Business Ontology domain, one preset in Scenario
Studio, the Impact Map, Mitigation & Recovery, Execute in S/4HANA (shown, never posted: the video writes nothing),
and the Ontology Agent before/after. The preset chosen in Scenario Studio carries to the next pages (the app keeps one
scenario across them). Figures come from the app's facts file, passed in by each segment script.

    from segments_ontology import NAV_ONTOLOGY, chapter
    NAV.update(NAV_ONTOLOGY)
    SEGMENTS[i:i] = chapter(...)
"""

NAV_ONTOLOGY = {
    "ont-model": "Ontology",
    "ont-scenario": "Scenario Studio",
    "ont-ripple": "Impact Map",
    "ont-mitigation": "Mitigation & Recovery",
    "ont-execute": "Execute in S/4HANA",
    "ont-agent": "Ontology Agent",
}


def chapter(prefix, *, domain, nodes, relationships, actions_spoken, preset_label, shock_spoken, hit_spoken,
            at_risk, protected_pct, plan_spoken, money, pct, fig, words):
    """The six segments. `prefix` keeps ids unique and ordered within the host script (e.g. "50")."""
    def seg(n, page, narration, title, figure, body, actions=None):
        return dict(id=f"{prefix}{n}_ont_{page.split('-')[-1]}", page=page, actions=actions or [("wait", 1500)],
                    narration=narration, popup=dict(title=title, figure=figure, body=body))

    return [
        seg("a", "ont-model",
            f"Now the part that turns analysis into action. [[slnc 300]] The {domain} domain in Snowflake's Business "
            f"Ontology governs the concepts this app runs on: [[slnc 200]] {words(nodes)} nodes and "
            f"{words(relationships)} relationships, [[slnc 200]] each bound to the views that hold its data, "
            f"[[slnc 200]] and governed actions: {actions_spoken}.",
            "Snowflake Business Ontology", f"{nodes} concepts",
            f"\"{domain}\" domain · {relationships} relationships · governed Action nodes bound to S/4HANA write-back procedures."),
        seg("b", "ont-scenario",
            f"Scenario Studio asks what if. [[slnc 250]] {shock_spoken} [[slnc 300]] The scenario follows the ontology's "
            f"relationships to everything it touches, and puts {money(at_risk)} at risk.",
            "Scenario Studio", fig(at_risk), f"{preset_label} · cash at risk, from the governed relationships.",
            actions=[("wait", 1200), ("click_text", preset_label), ("wait", 3500)]),
        seg("c", "ont-ripple",
            f"The impact map shows how it spreads, [[slnc 200]] step by step: {hit_spoken}",
            "Impact Map", "How it spreads", "Each hop is a governed relationship: entity, then the entities that depend on it.",
            actions=[("wait", 3000)]),
        seg("d", "ont-mitigation",
            f"Mitigation and recovery turns it into a plan. [[slnc 250]] Every proposal is one of the governed actions, "
            f"[[slnc 200]] {plan_spoken} [[slnc 250]] Together they protect {pct(protected_pct)} of what is at risk, "
            f"[[slnc 200]] and the rest is shown, not hidden.",
            "Mitigation & Recovery", f"{protected_pct:.1f}% protected",
            "Governed actions only · capped at the cash at risk · residual shown with its reason."),
        seg("e", "ont-execute",
            "Execute in S 4 HANA is governed write-back. [[slnc 250]] The plan becomes a change request, [[slnc 200]] "
            "a second person approves it, [[slnc 200]] the criteria are checked again when it posts, [[slnc 200]] every "
            "change writes an S A P change document, [[slnc 200]] and every posting can be reversed. [[slnc 300]] "
            "In this demo the S 4 HANA side is simulated; nothing is posted in this video.",
            "Execute in S/4HANA", "Approve · post · reverse",
            "Change request · second-person approval · criteria re-checked · change documents · reversal. Simulated S/4HANA."),
        seg("f", "ont-agent",
            "And the agent. [[slnc 250]] The same questions, before and after the agent can search the Business "
            "Ontology. [[slnc 250]] After, it answers from governed definitions and checks a decision against the "
            "action's own criteria, [[slnc 200]] instead of guessing.",
            "Ontology Agent", "Before · after",
            "Cortex Agent with Business Ontology search and the governed decision rules."),
    ]
