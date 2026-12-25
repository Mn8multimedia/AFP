# Addendum  /  Try a different input

Keep experiments in a private checkout. Record the baseline revision, input changes and output folder before comparing results.

### 01  /  Change the message

Follow the [campaign review skill](../../skills/campaign-review/SKILL.md) for a second campaign ID and one English copy change. Compare the English and Spanish posts at the same size. Hold photography, font environment and product labels constant. Expect the Spanish images to stay unchanged.

### 02  /  Remove the photography dependency

In a clean copy with no matching hero images or cache, run the [two-product example](../../briefs/example.yaml) twice.

~~~sh
python -m pipeline briefs/example.yaml --resolve mock
python -m pipeline briefs/example.yaml --resolve mock
~~~

Look for two synthetic generations, then two cache hits. Studio’s separate Addendum fixture uses three products. Neither exercise measures live provider quality or spend. [Provider setup and limits](../../README.md#test-missing-assets)

### 03  /  Find the copy limit

In a copy of the collection brief, use a new ID and replace one message with several hundred consecutive W characters. Validate, then export.

~~~sh
python -m pipeline briefs/long.yaml
python -m pipeline briefs/long.yaml --resolve mock --export outputs
~~~

Validation checks the brief. Export tests whether the text can fit the layout. Record which step failed and the actual error. Treat any partial folder as incomplete. See [composition tests](../../tests/test_compose.py).

### 04  /  Prepare a fresh workspace

~~~sh
python -m pipeline.scaffold demo_client
~~~

The [scaffold](../../pipeline/scaffold.py) creates folders for inputs, decisions, releases and handoffs under projects. The CLI still resolves assets relative to its repository asset directory. A new workspace does not automatically register a Studio campaign.

Use the [review checklist](sop.md) to compare a baseline and one revision. Keep one clear reason for every selection.

[CAS Wiki](README.md) · [Project overview](../../README.md) · [Start here](../../START_HERE.md)
