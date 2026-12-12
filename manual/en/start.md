This page is for both Kaipai Local and Kaipai Web; where only one of them has something, it says so.

## Finding your way around

- **The sidebar on the left**: “New”, “Search”, “Videos” (what all your projects have made), “Ideas” (ready-made kinds of video you can try once), “Workflows” and “Plugins”, then your projects by date.
- **“Settings” at the bottom left**: “Setup and models”, “Memory”, language and theme.
- **The middle**: the home page is one box to type in; inside a project it is your conversation with Kaipai.

## The guided tour

The first time you open Kaipai, the guided tour starts by itself: a pointer on screen clicks through each step while captions below explain it, and you make a whole video from a set of sample photos and music, from asking for it and watching the preview to exporting and downloading it, and then see where your videos, memory and ideas are. To take the tour again, click “Settings” at the bottom left, then “Setup and models”.

## Connect an AI model

Kaipai needs an AI model.

On Kaipai Local, in this order:

1. **Claude Code is signed in on this computer**: nothing to do; Kaipai uses it.
2. **Claude Code is installed but not signed in**: run `claude` in a terminal, sign in, then come back to Kaipai.
3. **You have a model API key** (Anthropic, OpenAI, DeepSeek, OpenRouter, or any other OpenAI-compatible service): click “Settings” at the bottom left, then “Setup and models”, pick the provider, then “Add a key…”.

“Setup and models” also lists the tools and keys already on this computer, and can set them up in one click.

Kaipai Web has only the third: enter an API key; see [Kaipai Web](web.md).

## Your first video

1. **Say what you want, add footage**: in the box on the home page, say what to make, for example “a 30-second vertical short with captions”, drag in videos, photos and music, and click “Start”. Kaipai creates a project and names it after what you said. No footage is fine too: with image and voice plugins, it finds a public-domain story for a script, then makes the pictures and the voice-over.
2. **Watch it work**: every step it takes shows in the conversation. Things that are yours to decide, like the shape and length of the video, it asks with a card; click an answer. Pictures, clips and voice-over it makes show in the conversation too, under the step that made them; click a picture to see it large. If a service refuses some content, it works out why and changes that before trying again; after three refusals in a row it stops and asks you.
3. **Watch the preview, say what to change**: each cut comes with a preview you can play right in the conversation. Not right? Say so, such as “bigger captions” or “faster pace”; it changes just that and doesn't redo the rest.
4. **Export**: when you're happy, click “Export final video” on that version, then “Download”. It also writes the post copy (title, description, tags).

Everything a project has made is under “Videos” at the top right of the project: open one to see its details, copy its post copy, or keep working on it.

## Have it remember your habits

Say “remember: my captions are always white with a black outline”, and Kaipai writes it down and follows it in every project from then on. It only remembers when you ask it to. “Memory” under “Settings” at the bottom left shows everything; you can change or delete each one, or write your own.

## What next

- Happy with how it went? Save it as a [workflow](workflows.md) and let it make the next one in the background.
- “Ideas” in the sidebar has ready-made kinds of video, each with a sample; click “Try it once” to make one the same way.

## Where projects live

On Kaipai Local, each project is a folder in `lev/projects/` in your home folder:

- `media/`: your footage;
- `output/`: finished videos and their post copy;
- `.lev/`: Kaipai's own data, such as the conversations and every cut version.

Projects and settings all live in `lev/`; updating or reinstalling Kaipai never touches it. To delete a project, move the pointer over it in the sidebar and click the bin.

On Kaipai Web your projects are on the server; use “Download” to save a finished video to your own device.
