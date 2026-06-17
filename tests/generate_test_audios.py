import wave
import struct
import os
import math

def create_mock_wav(filename, freq):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    sample_rate = 8000
    duration = 1.5
    num_samples = int(duration * sample_rate)
    
    with wave.open(filename, "w") as w:
        w.setparams((1, 2, sample_rate, num_samples, "NONE", "not compressed"))
        for i in range(num_samples):
            val = int(16383.0 * math.sin(2.0 * math.pi * freq * i / sample_rate))
            w.writeframes(struct.pack('h', val))
    print(f"Generated {filename}")

if __name__ == "__main__":
    create_mock_wav("audio/forest_sample.wav", 440)
    create_mock_wav("audio/bay_sample.wav", 554)
    create_mock_wav("audio/cliff_sample.wav", 659)
    create_mock_wav("audio/valley_sample.wav", 880)
