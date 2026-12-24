"""Report exact PCM differences and local timing offsets without modifying captures."""
from array import array
import hashlib
import json
from pathlib import Path
import sys
import wave

from check_release import require


def read_pcm(path):
    with wave.open(str(path), "rb") as wav:
        require(wav.getnchannels() == 2 and wav.getsampwidth() == 2 and
                wav.getframerate() == 48000, "Expected 48 kHz stereo PCM16")
        pcm = wav.readframes(wav.getnframes())
        require(len(pcm) == 4*wav.getnframes() and pcm, "Incomplete audio")
    samples = array("h", pcm)
    if sys.byteorder != "little":
        samples.byteswap()
    peaks = [max(map(abs, samples[i::2])) for i in (0,1)]
    require(all(peaks), "Silent channel in music checkpoint")
    return samples, {"sha256": hashlib.sha256(pcm).hexdigest(),
                     "samples_per_channel": len(samples)//2, "peaks": peaks}


def offsets(reference, actual):
    # Positive values mean the second stream arrives later. Skip silence
    # and ambiguous windows, and preserve the original exact comparison.
    count = min(len(reference), len(actual))//2
    result = []
    for pos in range(16, count-2064, 8000):
        a = reference[pos*2:(pos+2048)*2]
        if max(a) == min(a):
            continue
        def error(lag):
            b = actual[(pos+lag)*2:(pos+lag+2048)*2]
            return sum((x-y)**2 for x,y in zip(a,b))
        scores = sorted((error(i), i) for i in range(-12,13))
        if scores[0][0] != scores[1][0]:
            result.append({"sample": pos, "offset": scores[0][1]})
    return result


def compare_audio(folder, measure=True):
    detail = {}
    exact = True
    for width in (240, 320, 480):
        samples, info = read_pcm(folder/f"run-{width}/sound.wav")
        detail[str(width)] = info
        if width == 240:
            ref = samples
        elif samples != ref:
            exact = False
            if measure:
                info["windows"] = offsets(ref, samples)
    return {"exact": exact, "widths": detail}


if __name__ == "__main__":
    print(json.dumps(compare_audio(Path(sys.argv[1])), indent=2))

