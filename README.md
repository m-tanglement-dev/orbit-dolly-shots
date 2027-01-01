# How do I make the camera orbit an object in Blender?

**New Year's Eve Special: one free copy of each of 632 downloads, the first to claim it gets it: [tanglement.ai/first-one-free](https://tanglement.ai/first-one-free/?utm_source=github&utm_medium=readme&utm_campaign=nye)**

> **New Year's Special:** the first person to claim one of our Blender add-ons gets it free, Camera Shake, Light Manager and Many Cameras at Once among them. One free copy of each, no card, only an e-mail address: **[claim one](https://tanglement.ai/first-one-free/?utm_source=github&utm_medium=board&utm_campaign=nye)**. We make them; if a code is already taken, pick another item.

**Pictures and the free download: [Orbit and Dolly Shots](https://tanglement.ai/orbit-dolly-shots/?utm_source=github&utm_medium=readme&utm_campaign=places-1231).**

**Orbit and Dolly Shots** is a free add-on for Blender 4.2 and later. Select an object and press **Orbit**, **Dolly In** or **Crane Up**: you get a new camera that frames the object and moves around it.

![A desk lamp in three frames each of an orbit, a dolly in and a crane up](docs/orbit-dolly-crane.jpg)

## Install

1. Download `orbit_dolly_shots-1.0.0.zip` from the [latest release](../../releases/latest). Do not unzip it.
2. In Blender: Edit > Preferences > Get Extensions, open the arrow menu, choose **Install from Disk** and pick the zip.

## Use

1. Select the object.
2. Press `N` in the 3D view and open the **Shots** tab.
3. Press **Orbit**, **Dolly In** or **Crane Up**. A 5 second move is keyframed and the new camera becomes the scene camera.
4. Change the length, lens, space around the object or camera angle in the box at the lower left.

**Remove This Shot** takes the new camera and its rig away again.

## By hand, without an add-on

Add an empty at the object, parent the camera to it, give the camera a Track To constraint and keyframe the empty's Z rotation.

## Limits

- Each press makes a new camera; it does not add motion to a camera you already have.
- One move per camera: moves are not stacked and there is no camera shake.
- The end frame of the scene stays as it is unless you tick **Set Scene Length**.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). Copyright 2026 Tanglement. Questions: support@tanglement.ai

AI-Assisted. Created by a professional software engineer with AI assistance.

---

[Orbit and Dolly Shots on tanglement.ai](https://tanglement.ai/orbit-dolly-shots/?utm_source=github&utm_medium=readme&utm_campaign=traffic-1229); the paid Camera Moves add-on adds moves for a camera you already have, stacked like modifiers (10 moves $14, all 52 $25).
