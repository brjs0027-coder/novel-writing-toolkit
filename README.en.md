# Writing Room

[简体中文](README.md) · [日本語](README.ja.md) · **English**

Keep your novels on your computer and work with the AI client you already use. When you need a break from your desk, open the same chapter on your phone. Leave notes next to the lines that bother you. Back at your computer, send the text and notes together, then keep the original opening, take the new ending, and edit anything in between.

[**Windows portable**](https://github.com/brjs0027-coder/novel-writing-toolkit/releases/latest/download/novel-writing-toolkit.zip) · [**macOS source package**](https://github.com/brjs0027-coder/novel-writing-toolkit/releases/latest/download/writing-room-macos.zip) · [Release notes and checksums](https://github.com/brjs0027-coder/novel-writing-toolkit/releases/latest) · [Download all 21 Skills separately](https://github.com/brjs0027-coder/novel-writing-toolkit/releases/latest/download/MAX-writing-skills.zip)

![The English bookshelf with sample titles in the manuscript language](写作室/docs/English.png)

## First launch

1. Extract the whole ZIP into a writable folder. On Windows, open `写作室.exe`. On a Mac, open `打开写作室.command` with Python 3.11+ and SQLite installed.
2. Check **AI connection** on the bookshelf. Connect Codex, Claude Code, Antigravity, or a local Ollama model. Install and sign in to your chosen command-line client first. Accounts, model weights and credits are separate.
3. Choose a cover, import a manuscript or start a book from an idea. Open **How to use** on the shelf or inside a book for a guided tour. Use the globe to switch between English, Japanese and Simplified Chinese.

If your AI client can run commands locally, open the extracted folder and ask it to do the following.

> Read `writing-room-deploy/SKILL.md` in this folder. Start Writing Room in English using this client. Keep my existing library and model selection, open the local page and verify the connection.

To run from source, enter the `写作室` folder and run `python3 -B start.py --deploy codex --language en` with Python 3.11+. Substitute `claude` or `antigravity` as appropriate. For a local model use `--deploy ollama --model MODEL_NAME`.

## Tell your AI what you want

Open Writing chat, type a request, and choose **Ask AI**. The AI connected to this installation chooses an action and relevant Skills for this request. Your saved selection stays intact. You can also ask to skip Skills.

- “Revise this chapter using my notes.” Compare the result and choose which paragraphs to keep.
- “Translate the first three chapters into Japanese.” The translation gets its own book. Selecting a sentence limits the edit to that selection.
- “Prepare chapters 2–4 for Royal Road.” Check the site and chapters before you hand the submission to your AI.

Routing uses one additional request to the same AI. It asks a follow-up if a detail is missing. In current-chat mode, keep that conversation active to handle the next step.

## Working on a book

- **Revise** a paragraph directly or leave a note attached to it. Where dictation is available, check the transcript before saving it to the paragraph.
- **Send to AI** for comments or a revised draft. **Compare** opens both versions in the reading area. Choose the wording for each paragraph or type your own.
- **Skills** lets you combine up to six methods per book from a library that includes 21 public MAX Skills in all three languages. The public filter shows only bundled editions. Locally discovered and user-created Skills are separate from the download. Create your own on the computer, edit a copy or turn a Skill off. You can also let the assistant learn preferences from your notes and edits for this book.
- **Continue with AI** starts after the last chapter. Choose how many chapters to draft and when to stop for your review. **Progress & results** lets you read, pause and resume. The assistant can also compile characters, events and unresolved clues from existing chapters.
- **Book tools** includes translation, export and submission. Translate a range of chapters into a separate book. Submission requires a connected AI with browser access and a signed-in publishing account. Check the platform’s receipt for the outcome.

![Each paragraph has separate editing and annotation actions](写作室/docs/英文工作区.png)

## Use your phone

On the computer, open the phone editing panel and generate a QR code. Scan it in your phone browser on the same trusted local network. You can edit, annotate, compare versions and change the book’s Skills. Once saved, your changes are ready to send to AI from the computer.

**Keep the computer and Writing Room running.** No phone app is required. The local link uses HTTP. A paired device can read and change the library and request AI work. Keep the QR code private. Pairing lasts up to eight hours and can be revoked on the computer.

## Data and compatibility

- Your local database is `data/books.db`. Back it up before updating, stop the old service and keep your `data` folder. Local discovery looks for manuscripts in common writing folders. Clearly divided chapters may be imported automatically. You can turn discovery off. Originals are preserved.
- When you use a cloud client, relevant text may leave the computer and consume credits. For local inference, configure Ollama. The [current conversation option](写作室/writing-room-deploy/SKILL.md) needs an active agent that can fetch requests and return results. Opening a regular chat website alone does not connect it.
- The Windows package was launched and tested on Windows. Phone flows were tested in paired browser sessions with touch emulation. The macOS launch logic and browser handoff were tested without a physical Mac. Native phone and Mac verification remains outstanding. The standalone Mac companion requires Swift and the macOS SDK.

## Feedback

Choose **Feedback** on the bookshelf to open your email app with [zbb17910@gmail.com](mailto:zbb17910@gmail.com) and a subject filled in. You write and send the message. The GitHub Star link is separate.

[MAX on 𝕏](https://x.com/BbZ33415817501) · [Attribution](写作室/ATTRIBUTION.md) · [Third-party notices](写作室/licenses/) · [Full guide in Chinese](写作室/使用说明.md)
