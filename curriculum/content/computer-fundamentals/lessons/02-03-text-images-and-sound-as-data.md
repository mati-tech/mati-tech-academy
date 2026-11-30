---
title: Text, images and sound as data
module: 2
position: 3
minutes: 25
objectives:
  - Explain how text is stored using character codes (ASCII and Unicode)
  - Explain how images are stored as pixels with red, green and blue values
  - Explain how sound is stored as samples, and why files are compressed
skills: [data-representation]
sources:
  - title: "CS50x 2026, Lecture 0 notes"
    url: https://cs50.harvard.edu/x/notes/0/
  - title: "Unicode Consortium: What is Unicode?"
    url: https://www.unicode.org/standard/WhatIsUnicode.html
  - title: "Wikipedia: ASCII"
    url: https://en.wikipedia.org/wiki/ASCII
  - title: "Wikipedia: RGB color model"
    url: https://en.wikipedia.org/wiki/RGB_color_model
  - title: "Wikipedia: Digital audio"
    url: https://en.wikipedia.org/wiki/Digital_audio
---

## Why this matters

A computer can only store numbers, yet it shows you messages, photos and music. The trick is simple: agree on a way to turn each kind of media into numbers. Knowing these agreements explains why some text shows up as strange symbols, why photos take more space than documents, and what "compression" means.

## Text: a number for every character

Programs store text by giving every character a number, called a **character code**.

### ASCII

**ASCII** is an early standard that uses 7 bits to encode **128 characters**: English letters, digits, punctuation and some control codes. For example:

| Character | Code (decimal) | Code (binary) |
| --- | --- | --- |
| A | 65 | 01000001 |
| B | 66 | 01000010 |
| a | 97 | 01100001 |

So the word **Hi** is stored as two numbers: **72** (H) and **105** (i).

### Unicode

128 characters isn't enough for Russian, Chinese, Arabic, mathematical symbols or emoji. **Unicode** solves this by giving **a unique number to every character** in every writing system, so text can move between devices, programs and languages without changing. The first 128 Unicode characters are the same as ASCII. A common way to store Unicode text in files and on the web is an encoding called **UTF-8**.

> [!NOTE]
> When text appears as garbage like "ÐŸÑ€Ð¸Ð²ÐµÑ‚" instead of "Привет", the program is reading the numbers with the wrong encoding. The data is fine; the agreement is mixed up.

## Images: grids of coloured dots

A digital image is a grid of tiny dots called **pixels**. Each pixel's colour is stored as three numbers: how much **red**, **green** and **blue** light to mix. This is the **RGB** model. With one byte (0 to 255) for each colour:

| Colour | Red | Green | Blue |
| --- | --- | --- | --- |
| Black | 0 | 0 | 0 |
| White | 255 | 255 | 255 |
| Pure red | 255 | 0 | 0 |
| Yellow | 255 | 255 | 0 |

Three bytes per pixel give 256 × 256 × 256 = 16,777,216 possible colours.

**How big is a photo?** A Full HD image is 1920 × 1080 pixels. Uncompressed, that's 1920 × 1080 × 3 bytes = **6,220,800 bytes**, about 6.2 MB.

A **video** is simply a series of images shown quickly one after another, like a flipbook, usually with sound alongside.

## Sound: measuring a wave many times a second

Sound is a wave of changing air pressure. To store it, a computer **samples** the wave: it measures the wave's height many times per second and stores each measurement as a number.

- **Sample rate:** how many measurements per second. Audio CDs use **44,100** samples per second (44.1 kHz).
- **Bit depth:** how many bits store each measurement. CDs use **16 bits** (2 bytes).

One minute of CD-quality stereo (two channels) needs:

> 44,100 samples × 2 bytes × 2 channels × 60 seconds = **10,584,000 bytes**, about 10.6 MB.

## Compression: making files smaller

Raw images and sound are big, so most files are **compressed**:

- **Lossless** compression (like **PNG** images or **ZIP** files) shrinks the data so it can be restored exactly.
- **Lossy** compression (like **JPEG** photos, **MP3** music or most video) throws away details people barely notice, to make files much smaller.

That's why a phone photo is usually a few megabytes instead of the uncompressed size, and why repeatedly re-saving a JPEG slowly makes it look worse.

## Try it

1. Using the ASCII table above (B = 66, and letters go up by one), what is the code for **C**? For **c**?
2. How many bytes does an uncompressed 100 × 100 pixel image take with 3 bytes per pixel?
3. Is a ZIP file lossless or lossy? Why must it be?

Answers: 67 and 99; 30,000 bytes; lossless, because the original files must come back exactly.

## Summary

- Text is stored as character codes. ASCII covers 128 characters; Unicode gives a number to every character in every language.
- Images are grids of pixels; each pixel stores red, green and blue values.
- Sound is stored as samples of a wave: sample rate × bit depth × channels decides the size.
- Lossless compression restores data exactly; lossy compression drops details to save more space.

## Key terms

- **Character code:** The number that represents a character.
- **Unicode:** The standard that gives every character a unique number.
- **Pixel:** One dot in a digital image.
- **RGB:** Storing a colour as amounts of red, green and blue.
- **Sample rate:** How many times per second a sound wave is measured.
- **Lossy compression:** Making a file smaller by discarding details people barely notice.
