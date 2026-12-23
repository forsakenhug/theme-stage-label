# Theme Stage Label

Make a **new stylesheet copy** with an explicit staging label in the WordPress theme name. Useful when a staging build and a released build are listed together and otherwise display the same name.

```sh
python theme_stage_label.py release/style.css prepared/style.css
```

Create the prepared directory first; its stylesheet must not already exist. For example, `Theme Name: Example - v1.8.5` with `Version: 1.8.5` becomes `Theme Name: Example [staging]`. The version field and all other bytes stay unchanged. If the suffix is not an exact match for the version field, it is preserved and the label is appended. A second transformation does not duplicate the label.

This is for a conventional multiline WordPress header in the leading CSS comment, not for arbitrary CSS metadata. It does not deploy, activate, rename a theme folder, or touch the source file. Prepare the output inside a separate staging build directory and inspect it before handing it to your own deployment workflow.

```sh
python -m unittest -v
```
