# France Identité email template

[Back to configuration](CONFIGURATION.md#templates-images-and-attachments)

The [france-identite.html template](../template/html/france-identite.html) is
intended for simple professional correspondence: white background, a small
text header, a thin blue rule, left-aligned text, and a plain signature.
The default width is 720 pixels and adapts to smaller screens. Links are
underlined. The default accent is Bleu France `#000091`, from the
[DSFR primary palette](https://www.systeme-de-design.gouv.fr/static/html/v1.14/palette/primaire.html).

Arial and local fallback fonts keep the text readable without downloading a
font or displaying an image. Header branding is editable text. The template
does not require a logo file to render or deliver the example.

## Use in Markdown

The [complete example](../examples/france-identite.mailmd) contains its own
configuration and explicitly selects draft mode. It can be previewed with or
without personal preferences:

```powershell
python -m pyoutlookmailing --conf examples/france-identite.mailmd --preview audit-artifacts/france-identite/france-identite-preview.html
```

Append `--no-preferences` to ignore the Upref store. The destination directory
must already exist. Preview creates HTML only; it does not open Outlook.

For a mail under `mails/` or `examples/`, the presentation selector is:

```markdown
<!-- var(conf/paths/root) = ".." -->
<!-- var(conf/paths/jinja) = "template/jinja" -->
<!-- var(conf/paths/template) = "template/html" -->
<!-- var(model) = "france-identite" -->
<!-- var(template) = "france-identite.html" -->
<!-- var(subject) = "France Identité — suivi de nos échanges" -->
<!-- var(summary) = "Les points de suivi et les prochaines étapes." -->
<!-- var(author) = "Florent Tournois" -->
<!-- var(role) = "France Identité" -->

Bonjour,

Le contenu se rédige en **Markdown**.
```

The example also declares the image directory and the `examples/`, project,
and `mails/` resource roots, allowing shared Excel exclusions to be found.
The existing sender and blacklist rules apply to this template.

`france-identite` is a new renderer. The existing `fi` renderer and `FI.html` /
`FI2025.html` templates retain their previous behavior. Branded templates and
components are supplied in the repository and source archive.

## Shared profile

[examples/preferences.yaml](../examples/preferences.yaml) contains this profile.
Add the entry under your existing `profiles:` mapping to use it:

```yaml
  france-identite:
    email:
      template: france-identite.html
      model: france-identite
      lang: fr
      brand: "France Identité"
      author: "Florent Tournois"
      role: "France Identité"
      signoff: "Bien cordialement,"
      fi_width: 720
```

A campaign can then select `<!-- var(conf/profile) = "france-identite" -->`
and inherit these presentation fields. Keep its subject, summary, recipients,
and content in the mail. The self-contained example does not select a profile
automatically, so it also works before the profile has been installed. Ordinary
variables in the mail override presentation defaults from a selected profile.
No personal preferences are changed automatically.

## Variables

| Variable | Default / purpose |
| --- | --- |
| `brand` | `France Identité`; small text header. |
| `service` | Empty; optional service line below the brand. |
| `headline` | Empty; optional larger title before the body. |
| `subject`, `summary` | Subject and hidden inbox preview. |
| `lang` | `fr`; document language. |
| `author` | Empty; a nonempty value enables the signature. |
| `role` | Empty; optional role below the author. |
| `signoff` | `Bien cordialement,`; empty hides the closing line. |
| `website_url` | `https://france-identite.gouv.fr/`; empty hides the website. Only HTTP(S) links are accepted. |
| `website_label` | `france-identite.gouv.fr`; visible website label. |
| `footer_text` | Empty; optional short note below the website. |
| `fi_width` | `720` pixels, bounded between 480 and 800. Modern clients remain fluid. |
| `fi_accent` | `#000091`; header, rule, and link color. |
| `fi_text` | `#161616`; body text. |

The signature is generated after the Markdown body. Use the `author` / `role`
fields when the signature belongs to the template, or omit `author` when the
body already contains it. Headings, paragraphs, ordinary links, lists, and
tables remain available. Standalone images keep the application's normal
centering and CID support; `button2` remains available for an explicit button.

## Compatibility and checks

The layout uses presentation tables, inline typography, explicit background
colors, an Outlook-only fixed-width container, and mobile padding adjustments.
It loads no scripts, external stylesheets, fonts, or images by default.

Automated checks cover preview, profile selection, text escaping, URL policy,
buttons, and simulated delivery. They do not certify visual rendering after
Outlook rewrites the HTML or a receiving client changes dark-mode colors.
