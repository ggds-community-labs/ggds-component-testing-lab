# Contributing to the GGDS Component Testing Lab

Use an isolated branch and a draft PR. Start from the latest stacking base
documented on the project board rather than rewriting a dependency branch.

1. Verify the class names, variants and token names against the installed GGDS
   release. Treat the manifest as an inventory, not a guarantee of tested
   support. Link the source of any newly redistributed asset and include its
   licence. Keep fictional content separate from official claims.
2. Include a working standalone specimen, a concise description, keyboard and
   screen-reader notes, and an implementation snippet. Do not invent official
   component names or copy from a private deployment.
3. Run the README test commands. Include axe findings, reflow at 320px and
   against long content, and the results of manual checks for keyboard, zoom,
   reduced motion and the supported target browsers. Automated success alone
   cannot establish accessibility compliance.
4. Measure relevant cold and warm transfers against performance issue #1.
   Keep the gallery useful without JavaScript; add interactive JS only to the
   routes that need it.

For security-sensitive issues, see [SECURITY.md](SECURITY.md).
