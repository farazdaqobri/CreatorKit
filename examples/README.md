# Try a two-clip export

These two silent, three-second gradient clips and matching subtitles were generated for this project. You can use them under the repository's MIT license.

1. [Download the sample ZIP](https://github.com/farazdaqobri/CreatorKit/raw/refs/heads/main/examples/CreatorKit-samples.zip) and extract it into a writable folder. Leave each SRT beside its MP4.
2. [Install CreatorKit](../README.md#install). You need FFmpeg with libass. The Windows x64 executable is unsigned. You can also use the Python source.
3. Select **Burn in subtitles**, choose **gold**, then **Choose files**. Select only Blue hour.mp4 and Daybreak.mp4. Select **Export queue**.
4. Open Blue hour-gold.mp4 and Daybreak-gold.mp4. Both should show gold text saying "A little light goes a long way." The two originals should be unchanged.

Prefer the command line? From the repository root, substitute the paths to the two extracted clips.

    python creatorkit.py style "Blue hour.mp4" Daybreak.mp4 --style gold

[Share your result](https://github.com/farazdaqobri/CreatorKit/issues/new?template=trial.yml) even if you stopped at setup. GitHub issues are public. Omit client information, usernames and full paths.
