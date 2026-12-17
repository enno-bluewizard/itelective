import reflex as rx


def photo_upload(upload_id: str, on_drop, preview_url, on_clear, url_value, on_url_change) -> rx.Component:
    """Choose-a-photo box + optional image link field + remove button."""
    return rx.vstack(
        rx.upload(
            rx.vstack(
                rx.icon("image-plus", size=26, color="var(--indigo-9)"),
                rx.text("Click to choose a photo, or drop it here", size="2", weight="medium"),
                rx.text("JPG, PNG, WEBP or GIF · up to 5 MB", size="1", color="gray"),
                align="center",
                spacing="1",
            ),
            id=upload_id,
            accept={"image/png": [".png"], "image/jpeg": [".jpg", ".jpeg"],
                    "image/webp": [".webp"], "image/gif": [".gif"]},
            max_files=1,
            multiple=False,
            on_drop=on_drop,
            on_drop_rejected=rx.toast.error(
                "That file can't be used. Choose one JPG, PNG, WEBP or GIF image.", position="bottom-right"
            ),
            border="1.5px dashed var(--indigo-7)",
            border_radius="12px",
            padding="18px",
            width="100%",
            cursor="pointer",
            background="var(--indigo-2)",
        ),
        rx.cond(
            url_value != "",
            rx.hstack(
                rx.image(src=preview_url, height="56px", width="56px", object_fit="cover", border_radius="8px"),
                rx.text("Photo selected", size="2", color="gray"),
                rx.spacer(),
                rx.button(rx.icon("x", size=14), "Remove", size="1", variant="soft", color_scheme="red",
                          on_click=on_clear),
                width="100%",
                align="center",
            ),
        ),
        rx.input(placeholder="…or paste an image link (https://…)", value=url_value,
                 on_change=on_url_change, width="100%"),
        spacing="2",
        width="100%",
    )
