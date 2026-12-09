# TorKlick website

German website source for TorKlick, a free, noncommercial iPhone hockey score counter for adult scorekeepers.

## Status

Website source is ready for preview. The public website has **not been deployed**. Author identity and postal contact information must be confirmed before release; publication builds are blocked until `website/author.json` is complete.

## Pages

- Product introduction
- User instructions
- Support and FAQs
- Privacy information for the app, website, and support email
- Author information / Impressum

## Local preview

Requires Python 3; no third-party packages are needed.

```sh
python3 scripts/build_website.py --preview
python3 -m http.server 8765 --directory _site --bind 127.0.0.1
```

Open http://127.0.0.1:8765/ . Preview output includes an unpublished notice and noindex metadata.

## Publication

Confirm the public legal name and postal address in `website/author.json`, and review the privacy policy against actual processing. Then run `python3 scripts/build_website.py`.

Configure repository Settings → Pages → Source as GitHub Actions. Run **Publish TorKlick website** manually when publication is authorized. Ordinary pushes do not deploy the site. The workflow uploads only the generated `_site` directory.

The expected future site URL is https://daniilleksin.github.io/torklick-site/ . This is not a verified live deployment.

Do not add private app source, personal notes, credentials, or unpublished contact details to this public repository.

## Contact

hello.torklick@proton.me
