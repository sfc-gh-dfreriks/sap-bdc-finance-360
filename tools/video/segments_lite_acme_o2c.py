"""Script for the Warp Core Lite walkthrough: a branded Orders to Cash deployment for Acme Corporation.

One entry per beat. Narration sets each segment's length; actions run BEFORE the line.

Acme Corporation is a fictional customer; its logo is an original retro wordmark
(~/Documents/SAP/Lite_Acme_O2C_Demo/acme_logo.svg), not the Warner Bros. artwork.

Facts, read from Lite's own API on 2026-12-14 (template 09_order_to_cash):
  * 18 pages, 7 sources (SAP ECC, SAP S/4HANA, Salesforce + CPQ, carrier TMS, real-time visibility,
    AR automation, bank statements), Bill of Material code FIN002, template database MFG_ORDER_TO_CASH.
  * A new profile with short name ACME gets database MFG_ORDER_TO_CASH_ACME.
  * The Cortex story draft takes about 35 s; a zip + installer + GitHub dry-run publish about 70 s.
The story Cortex drafts is generated live, so the narration does not quote it.

Before a capture run, delete any earlier profile: DELETE /api/profiles/acme-corporation-09-order-to-cash.
"""

LOGO = "/Users/dfreriks/Documents/SAP/Lite_Acme_O2C_Demo/acme_logo.svg"

# Acme palette, in PALETTE_KEYS order: primary, dark, deeper, light, pale, cyan.
ACME = ["#C8102E", "#7A0A0A", "#3D0505", "#FFC72C", "#FFF4D6", "#F2A900"]

NAV = {}  # Lite is one flow, driven by its own buttons.

PUBLISH_BTN = "button.primary:has-text('Publish')"

SEGMENTS = [
    # ------------------------------------------------------------ pick
    dict(
        id="00_open", page="pick", actions=[("wait", 1200)],
        narration=(
            "This is Warp Core Lite. [[slnc 300]] It's the tool an S E uses to publish a pre-built use case, "
            "branded for one customer, [[slnc 200]] several times a week. [[slnc 350]] Pick a use case, brand it, "
            "tell its story, publish it. [[slnc 300]] The template itself is never changed."
        ),
        popup=dict(title="Warp Core Lite", figure="Pick · Brand · Publish",
                   body="Brand and publish a pre-built use case. Everything you change lands only in the published package."),
    ),
    dict(
        id="01_catalog", page="pick", actions=[("scroll_to", "Pre-built use cases"), ("wait", 1200)],
        narration=(
            "Today's customer is Acme Corporation, [[slnc 200]] and the use case is Orders to Cash. [[slnc 300]] "
            "Eighteen pages, from the quote to the cash on the bank statement, [[slnc 200]] over seven sources: "
            "two S A P instances, Salesforce, carrier tracking, A R automation and the bank."
        ),
        popup=dict(title="Template 09 · Orders to Cash", figure="18 pages",
                   body="SAP ECC + S/4HANA, Salesforce CPQ, carrier and visibility feeds, AR automation, bank statements · BOM FIN002."),
    ),
    dict(
        id="02_new_profile", page="pick",
        actions=[("click_css", "button.tcard:has(b:text-is('Orders to Cash'))"),
                 ("type_slow", "input[placeholder='Acme Manufacturing']", "Acme Corporation"),
                 ("type_slow", ".modal input[placeholder='Acme']", "ACME"),
                 ("wait", 1500)],
        narration=(
            "A new profile needs only the customer's name. [[slnc 250]] The short name sets the database. "
            "[[slnc 300]] Every customer opportunity gets one profile, [[slnc 200]] so the next publish for Acme "
            "starts from here."
        ),
        popup=dict(title="New profile", figure="Acme Corporation",
                   body="Customer name, optional short name and website. One profile per customer opportunity."),
    ),
    # ------------------------------------------------------------ brand
    dict(
        id="10_target", page="brand",
        actions=[("click_button", "Create profile"), ("wait_for_text", "Customer and target", 15000), ("wait", 1500)],
        narration=(
            "Lite proposes a database of its own, [[slnc 200]] M F G Order to Cash Acme. [[slnc 300]] The "
            "template's database is refused as a target, [[slnc 200]] so a customer build can never "
            "overwrite the master."
        ),
        popup=dict(title="Customer and target", figure="MFG_ORDER_TO_CASH_ACME",
                   body="Database, warehouse and package version for this customer. The template database is never written."),
    ),
    dict(
        id="11_logo", page="brand",
        actions=[("scroll_to", "Propose from website"), ("upload", "input[type=file]", LOGO), ("wait", 1500)],
        narration=(
            "Now the branding. [[slnc 250]] For a real customer, Lite reads the palette and logo from their "
            "website. [[slnc 300]] Acme has no website, [[slnc 150]] so here I upload the logo myself."
        ),
        popup=dict(title="Branding · logo", figure="Upload",
                   body="Propose from the customer's website, or upload SVG, PNG, JPEG or WebP up to 1 MB."),
    ),
    dict(
        id="12_palette", page="brand",
        actions=[("fill", "label:has-text('Display name') input", "Acme Corporation"),
                 ("fill", "label:has-text('Wordmark') input", "ACME"),
                 *[("set_color", i, c) for i, c in enumerate(ACME)],
                 ("click_text", "Branding confirmed"), ("wait", 2000)],
        narration=(
            "Then the six colours: [[slnc 200]] Acme red, a dark brick, [[slnc 150]] and the yellow from the "
            "crate. [[slnc 350]] Watch the live preview on the right. [[slnc 250]] The sidebar, banner and use "
            "case page change as I edit."
        ),
        popup=dict(title="Branding · palette", figure="Acme red",
                   body="Six colours, display name and wordmark. The live preview shows the customer's app as you edit."),
    ),
    dict(
        id="13_scope", page="brand",
        actions=[("scroll_to", "switched-off sources are not built"), ("click_button", "Shipments in Motion"),
                 ("click_text", "Real-time visibility platform"), ("wait", 1500)],
        narration=(
            "Scope is next. [[slnc 250]] Acme has no real-time visibility platform, [[slnc 200]] so I switch "
            "that source off, along with the Shipments in Motion page. [[slnc 300]] A source that's off isn't "
            "built or loaded, [[slnc 200]] and a page that's off is hidden in the app."
        ),
        popup=dict(title="Scope", figure="17 of 18 pages",
                   body="Switched-off pages are hidden; switched-off sources are not built or loaded."),
    ),
    dict(
        id="14_story_ask", page="brand",
        actions=[("scroll_to", "What should the demo show?"),
                 ("type_slow", "input[placeholder^='Cut DSO']", "Cut Acme Corporation's DSO and late shipments across order to cash"),
                 ("click_button", "Draft with Cortex"), ("wait", 1000)],
        narration=(
            "Last, the story. [[slnc 250]] One line on what the demo should show, [[slnc 200]] and Cortex drafts "
            "the title, objective, scope and guided demo stops. [[slnc 350]] It's limited to the pages still in "
            "scope, [[slnc 200]] so it can't promise a page Acme won't see."
        ),
        popup=dict(title="Story", figure="Draft with Cortex",
                   body="A one-line ask plus pasted notes, drafted by Cortex into title, objective, scope and demo stops."),
    ),
    dict(
        id="15_story_draft", page="brand",
        actions=[("wait_for_text", "Story confirmed", 120000), ("scroll_to", "In scope (one per line)"), ("wait", 2500)],
        narration=(
            "Here's the draft. [[slnc 250]] Every stop is tied to a real page, [[slnc 200]] and anything the app "
            "can't show is listed as left out, rather than invented. [[slnc 300]] I can edit any of it before I "
            "confirm."
        ),
        popup=dict(title="Story · Cortex draft", figure="Guided demo",
                   body="Title, objective, scope and demo stops, limited to the pages in scope. Edit, then confirm."),
    ),
    dict(
        id="16_confirm", page="brand",
        actions=[("click_text", "Story confirmed"), ("scroll_to", "Customer and target"), ("wait", 1500)],
        narration=(
            "I confirm the story, [[slnc 200]] and the profile is ready. [[slnc 300]] Branding, scope and story "
            "are all saved in Acme's profile, [[slnc 200]] not in the template."
        ),
        popup=dict(title="Profile ready", figure="Saved",
                   body="branding.json, brief.json and the scope live in the profile folder, applied only to the package."),
    ),
    # ------------------------------------------------------------ publish
    dict(
        id="20_publish_screen", page="publish",
        actions=[("click_css", PUBLISH_BTN), ("wait_for_text", "Warp core", 15000),
                 ("click_css", "label.target:has-text('Private GitHub repo') input"), ("wait", 1200)],
        narration=(
            "On to publish. [[slnc 250]] The package zip is always built first. [[slnc 200]] I add the "
            "self-executing installer, [[slnc 150]] and a dry run of the private GitHub repo. [[slnc 300]] "
            "Nothing is pushed and no Snowflake account is touched."
        ),
        popup=dict(title="Publish targets", figure="zip · installer · GitHub",
                   body="Package always first; the GitHub target is a dry run that prints the commands."),
    ),
    dict(
        id="21_warp_core", page="publish",
        actions=[("click_css", PUBLISH_BTN), ("wait", 2500)],
        narration=(
            "And here's the warp core, [[slnc 200]] the same engine as Warp Core Studio. [[slnc 300]] It spins up "
            "while the packager runs, [[slnc 200]] and each ring lights as a target finishes. [[slnc 350]] First "
            "the package: [[slnc 150]] assemble, scrub, leak check, validate. [[slnc 300]] Then the installer, "
            "[[slnc 150]] one file Acme double clicks, [[slnc 200]] that unpacks the package and opens the "
            "install wizard."
        ),
        popup=dict(title="Warp core · running", figure="Same engine as Studio",
                   body="Package (zip) → installer → GitHub. Each ring lights as its target finishes."),
    ),
    dict(
        id="22_published", page="publish",
        actions=[("wait_for_text", "Acme Corporation published", 240000), ("wait", 2500)],
        narration=(
            "Published. [[slnc 300]] On the right are the downloads: [[slnc 200]] the zip, the installers for "
            "Mac and Windows, [[slnc 200]] the customer guide and the solution deep dive. [[slnc 300]] Every "
            "publish is in the history, with the template version it came from."
        ),
        popup=dict(title="Published", figure="Downloads + history",
                   body="Zip, macOS and Windows installers, customer guide, solution deep dive. Every publish is recorded."),
    ),
    dict(
        id="23_close", page="publish", actions=[("wait", 1500)],
        narration=(
            "That's Acme's Orders to Cash, [[slnc 200]] branded and packaged in a few minutes, [[slnc 250]] "
            "from a template nobody had to touch. [[slnc 350]] The next customer is one duplicate away."
        ),
        popup=dict(title="Next customer", figure="Duplicate",
                   body="Same customer, another use case keeps the branding. Another customer starts fresh."),
    ),
]
