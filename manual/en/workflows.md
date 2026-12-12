Once you've made a video you're happy with, save how you made it as a workflow. Give it a new topic or new footage, and Kaipai makes the next one in the background by itself, with nobody watching. Most of the videos on the [Videos page](https://seqi.usehooo.com/en/works/) were made this way, by two workflows, one after another.

## Save a workflow

After a video you like, click “Save as workflow” at the top right of the project, or say “save this as a workflow”. Kaipai asks you a few things first:

- What changes each time: a different story, a different video. These are the workflow's **inputs**.
- What to do in the unusual cases: no one speaks in the video, a clip is too long or too short.
- What each run delivers (the video, a cover, post copy) and the most a run may spend ($2 by default).

It shows you the method in plain words and saves it only when you agree. The “Story shorts” workflow, for example, has just two inputs: a topic and a story.

## Run it in the background

Say “run it on these videos”, or “use the Story shorts workflow to make Nie Xiaoqian, The Painted Wall and Yingning”.

- Each run works in a new project of its own; the video ends up in that project's `output/`.
- Up to 50 runs at a time. How many run at once depends on this computer's memory and CPU; the rest wait their turn.
- A run stops when it reaches its spending limit.
- To see how they're going, ask “how are the workflow runs going?”, or run `kaipai run` in a terminal.

## Background tasks

No workflow needed, just a job to hand off? Say “make a short from each of these videos, in the background”. Kaipai hands each job to a background agent, each in a new project. In a terminal, `kaipai task` shows how they're going and can stop one.

## Getting better over time

- **Feedback**: watch a video a workflow made and say what to change in that video's project (“the captions are too small”). Kaipai fixes that video and improves the workflow, so every run after that follows it.
- **Reviews**: when you start runs, ask for “review each one”. After each run, Kaipai watches the video like a first viewer, writes a short review, and works problems that would come back every time into the workflow.
- **Schedules**: say “run this workflow at 8, 12 and 4 every day and review each one”, and Kaipai starts the runs on time; each run picks a topic it hasn't made yet. Runs start while Kaipai is running.

## Ideas

Workflows are yours; ideas are ready-made. “Ideas” in the sidebar lists kinds of video Kaipai can make, each with a sample. Click “Try it once” to make one in a conversation; if you like it, click “Keep” and it becomes a workflow of your own to change and run as often as you like.

## Kaipai Web

On Kaipai Web the Workflows page is for admins only; everyone else can try things under “Ideas”. To save workflows of your own and run batches in the background, use Kaipai Local; see [Kaipai Web or Kaipai Local](choose.md).
