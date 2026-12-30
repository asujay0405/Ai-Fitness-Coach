
import streamlit as st
from copy import deepcopy

def edit_planner_profile(questions, responses, prefix):
    updated = deepcopy(responses)

    with st.expander("✏️ Edit Profile Information"):
        st.caption("Update only the information that has changed.")

        with st.form(prefix + "_edit_form"):

            def render(config, old, label, key):
                kind = config["type"]

                if kind == "selectbox":
                    options = config["options"]
                    index = options.index(old) if old in options else None
                    return st.selectbox(
                        label, options, index=index, key=key
                    )

                if kind == "multiselect":
                    options = config["options"]
                    defaults = [
                        x for x in (old or []) if x in options
                    ]
                    return st.multiselect(
                        label, options, default=defaults, key=key
                    )

                if kind == "text_area":
                    return st.text_area(
                        label, value=old or "", key=key
                    )

                if kind in ("number", "slider"):
                    limits = config.get("range", [0, 1000])
                    low = config.get("min", limits[0])
                    high = config.get("max", limits[1])

                    if old is None:
                        if kind == "slider":
                            st.caption(label + ": not previously answered")
                            return None
                        return st.number_input(
                            label, min_value=low, max_value=high,
                            value=None, key=key
                        )

                    if isinstance(low, int) and isinstance(high, int):
                        value = max(low, min(high, int(old)))
                    else:
                        low, high = float(low), float(high)
                        value = max(low, min(high, float(old)))

                    widget = (
                        st.slider if kind == "slider"
                        else st.number_input
                    )

                    return widget(
                        label, min_value=low, max_value=high,
                        value=value, key=key
                    )

                return old

            for q in questions:
                qid = q["id"]
                old = responses.get(qid)

                st.markdown("**" + q["question"] + "**")

                if q["type"] == "form":
                    previous = old if isinstance(old, dict) else {}
                    values = deepcopy(previous)

                    for name, config in q["fields"].items():
                        value = render(
                            config,
                            previous.get(name),
                            config.get(
                                "label",
                                name.replace("_", " ").title()
                            ),
                            prefix + "_" + qid + "_" + name
                        )
                        if value is not None:
                            values[name] = value

                    if values:
                        updated[qid] = values

                else:
                    value = render(
                        q, old, "Your answer",
                        prefix + "_" + qid
                    )
                    if value is not None:
                        updated[qid] = value

                st.divider()

            submitted = st.form_submit_button(
                "🔄 Update and Regenerate Plan",
                type="primary"
            )

        if submitted:
            return updated

    return None
