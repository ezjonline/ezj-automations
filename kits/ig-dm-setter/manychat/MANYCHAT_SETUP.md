# ManyChat setup (the clicks)

ManyChat's API can create fields and tags (`scripts/provision_manychat.py` does that) but it cannot build automations. These three are clicked by hand. About 15 minutes.

Check the account name top left before every step. Everything below belongs in the account connected to the Instagram you are setting up.

## Before you start

1. ManyChat is on **Pro** for this account. The API and External Request both need it.
2. Instagram app, logged in as the business: Settings and activity, Messages and story replies, Message controls, Connected tools, **Allow access to messages ON**.
3. `scripts/provision_manychat.py --apply` has run, so `force_on`, `bot_paused`, `last_magnet_sent` and the tag `needs_human` exist.
4. The n8n workflow is imported and **active**, and you copied its **Production URL** from the Webhook node (it ends in `/webhook/ig-dm-setter`).

## 1. The keyword automation (this is what arms a lead)

The setter stays silent with everyone until an automation arms them. This is on purpose: your friends, clients and family never get a bot reply.

1. **Automation**, **+ New Automation**, start from scratch.
2. Trigger: **User comments on your Post or Reel**. Pick the post (or all posts) and the keyword, for example `GUIDE`. Turn on the public reply to the comment if you want one.
3. Add a second trigger to the same automation: **User sends a message** with the same keyword, so people who DM the word get the same thing.
4. First message: deliver the freebie (the link to your guide, your price list, whatever you promised in the post).
5. **+ Add step**, **Actions**, **+ Action**, **Set Custom Field**: `force_on` = `true` (Yes).
6. Same Actions block, another **Set Custom Field**: `last_magnet_sent` = a short name for the freebie, like `pricing guide`. One line, no line breaks.
7. Last message: one easy question that starts the conversation, like "quick one, is this for your own business or are you still figuring it out?". No link. Do **not** add "wait for reply" or a user input block after it. The lead's answer must fall through to the Default Reply below, which is where the setter picks it up.
8. **Set Live**.

Make one of these per keyword. Same pattern every time: freebie, set the two fields, one question.

## 2. The Default Reply (this is what sends every DM to the setter)

1. **Automation**, **Default Reply**, Instagram. Open it and delete any starter message in it.
2. **+ Add step**, **Actions**, **+ Action**, **External Request**.
   - Request type: **POST**
   - Request URL: your n8n Production URL
   - Headers: none
   - Body: **JSON**, paste this, then swap each `[ ... ]` for the matching variable from **+ Add Variable** (system fields), keeping the quotes:

```
{
  "id": "[Contact Id]",
  "ig_username": "[Instagram Username]",
  "last_input_text": "[Last Text Input]"
}
```

   `Contact Id` may be listed as **User Id**, `Instagram Username` as **IG Username**, and `Last Text Input` as **Last User Freeform Input**. The username lets the DM Bot Control template find a lead by handle. Ignore the "Invalid JSON" warning in the preview, it cannot read variables. Leave **Response mapping** empty.
3. Nothing after the External Request. **Set Live**, and check the Default Reply switch is on.

Why the reply does not come back through ManyChat: the AI can take longer than ManyChat's 10 second limit on External Requests, so n8n answers ManyChat at once and sends the reply bubbles itself through the ManyChat API.

## 3. The human alert

When the setter decides a person needs you, it tags the lead `needs_human` and goes quiet for them.

1. **Automation**, **Rules**, **+ New Rule**.
2. Trigger: **Tag applied**, `needs_human`.
3. Action: **Notify Admins**. Message: `DM setter needs you on {{first name}}, open Live Chat`.
4. **Set Live**.

When you are done with that chat, set the lead's `bot_paused` back to `false` in Live Chat (contact panel, custom fields) and remove the tag if you want the setter back on.

## Taking over a chat yourself

The setter only sees the lead's latest message, never what you type by hand. Before you reply to a lead yourself, set their `bot_paused` to `true` in Live Chat, or the setter will answer too. For a one tap phone switch, add the free DM Bot Control template: ezjonline.com/resources/dm-bot-control
