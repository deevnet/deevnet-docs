# Deevnet IoTaaS flyer

A one-page US Letter flyer for CARPE meetups, aimed at people who might become tenants.
`deevnet-iotaas-flyer.pdf` is the copy to print. `flyer.py` builds it. The site doesn't publish this folder.

## Rebuild it

```bash
python3 -m venv /tmp/flyer-venv
/tmp/flyer-venv/bin/pip install reportlab qrcode pillow
/tmp/flyer-venv/bin/python print/carpe-flyer/flyer.py
```

This writes `deevnet-iotaas-flyer.pdf` next to the script. The kit photo comes from
`content/20260210_160235.jpg`.

## Printing

Print at **Actual size** on Letter paper. The footer sits 0.25 in above the bottom edge
(`FB = 18` in the script), which keeps it whole on printers that can't print to the edge.

## Wording

Say "your tenant", never "your backend".
