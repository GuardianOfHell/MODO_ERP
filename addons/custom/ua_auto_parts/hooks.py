def post_init_hook(env):
    cleanup_odoobot_mentions(env)

    env["res.users"].with_context(active_test=False).search([]).write({"lang": "uk_UA"})
    env["res.partner"].with_context(active_test=False).search([]).write({"lang": "uk_UA"})


def cleanup_odoobot_mentions(env):
    """Replace OdooBot branding in records created before XML data is loaded."""

    new_name = "Система MODO ERP"
    new_email = "system@modo-erp.local"
    formatted_email = f'"{new_name}" <{new_email}>'

    for xmlid in ("base.partner_root", "base.user_root"):
        try:
            record = env.ref(xmlid).sudo()
        except ValueError:
            continue
        values = {"name": new_name}
        if "email" in record._fields:
            values["email"] = new_email
        if "lang" in record._fields:
            values["lang"] = "uk_UA"
        record.write(values)

    messages = env["mail.message"].sudo().search(
        [
            "|",
            "|",
            "|",
            ("author_id.name", "ilike", "OdooBot"),
            ("body", "ilike", "OdooBot"),
            ("subject", "ilike", "OdooBot"),
            ("email_from", "ilike", "odoobot"),
        ]
    )
    for message in messages:
        values = {}
        if message.body:
            body = message.body.replace("OdooBot", new_name).replace("o_odoobot_command", "o_system_command")
            if "Чат Odoo допомагає" in body:
                body = (
                    "<p>Вітаємо,<br>Внутрішній чат допомагає співробітникам ефективно "
                    "співпрацювати. Це системне повідомлення можна ігнорувати.</p>"
                )
            values["body"] = body
        if message.subject and "OdooBot" in message.subject:
            values["subject"] = message.subject.replace("OdooBot", new_name)
        if message.email_from and "odoobot" in message.email_from.lower():
            values["email_from"] = formatted_email
        if values:
            message.write(values)

    if "discuss.channel" in env:
        for channel in env["discuss.channel"].sudo().search([("name", "ilike", "OdooBot")]):
            channel.name = channel.name.replace("OdooBot", new_name)
