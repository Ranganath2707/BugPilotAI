
class ValidationExtractor:

    def extract_validation(self, element):

        validation = element.evaluate("""
            el => ({

                required:
                    el.hasAttribute("required"),

                aria_required:
                    el.getAttribute("aria-required")
                    === "true",

                min_length:
                    el.getAttribute("minlength"),

                max_length:
                    el.getAttribute("maxlength"),

                min_value:
                    el.getAttribute("min"),

                max_value:
                    el.getAttribute("max"),

                step:
                    el.getAttribute("step"),

                pattern:
                    el.getAttribute("pattern"),

                readonly:
                    el.hasAttribute("readonly"),

                disabled:
                    el.matches(":disabled"),

                multiple:
                    el.hasAttribute("multiple"),

                accept:
                    el.getAttribute("accept"),

                autocomplete:
                    el.getAttribute("autocomplete"),

                options:
                    el.tagName === "SELECT"
                    ? Array.from(el.options).map(
                        option => ({
                            text: option.text.trim(),
                            value: option.value,
                            disabled: option.disabled ||
                                Boolean(
                                    option.closest(
                                        "optgroup[disabled]"
                                    )
                                )
                        })
                    )
                    : [],

                form_id:
                    el.form
                    ? el.form.id || null
                    : null,

                form_name:
                    el.form
                    ? el.form.getAttribute("name")
                    : null,

                form_method:
                    el.form
                    ? el.form.method
                    : null

            })
        """)

        for field in ["min_length", "max_length"]:

            value = validation[field]

            if value is not None:

                try:
                    validation[field] = int(value)

                except ValueError:
                    validation[field] = None

        return validation

    def extract_forms(self, page):

        forms = page.locator("form").evaluate_all("""
            forms => forms.map((form, index) => ({

                form_reference:
                    "FORM_" +
                    String(index + 1).padStart(3, "0"),

                id: form.id || "",

                name:
                    form.getAttribute("name") || "",

                method: form.method,

                no_validate: form.noValidate,

                total_controls:
                    form.elements.length,

                required_fields:
                    Array.from(form.elements).filter(
                        el => el.hasAttribute("required")
                    ).length,

                fields:
                    Array.from(form.elements)
                    .filter(
                        el => el.type !== "hidden"
                    )
                    .map(el => ({

                        tag: el.tagName.toLowerCase(),

                        id: el.id || "",

                        name:
                            el.getAttribute("name") || "",

                        type: el.type || "",

                        required:
                            el.hasAttribute("required")

                    }))

            }))
        """)

        return forms
