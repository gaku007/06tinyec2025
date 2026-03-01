import numpy as np
import wave
import struct
import os

# サンプリングレート
SAMPLE_RATE = 44100

# BPM設定（1分は60秒、1拍あたりの時間を計算）
BPM = 120
BEAT_DURATION = 60.0 / BPM  # 1拍あたりの秒数

def midi_to_frequency(midi_number):
    """MIDIナンバーから周波数を計算"""
    # A4（MIDI 69）= 440Hz を基準
    frequency = 440 * (2 ** ((midi_number - 69) / 12))
    return frequency

def generate_tone(frequency, duration, volume=0.3):
    """周波数と長さから音声データを生成"""
    samples = int(SAMPLE_RATE * duration)
    if samples == 0:
        return np.array([], dtype=np.float32)
    t = np.linspace(0, duration, samples)
    # 正弦波を生成
    wave_data = volume * np.sin(2 * np.pi * frequency * t)
    return wave_data.astype(np.float32)

def add_envelope(audio_data, attack_time=0.01, release_time=0.05):
    """AIやポップアーティファクトを減らすためのエンベロープを追加"""
    samples = len(audio_data)
    attack_samples = int(SAMPLE_RATE * attack_time)
    release_samples = int(SAMPLE_RATE * release_time)
    
    envelope = np.ones(samples)
    
    # Attack
    if attack_samples > 0:
        envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
    
    # Release
    if release_samples > 0:
        envelope[-release_samples:] = np.linspace(1, 0, release_samples)
    
    return audio_data * envelope

def play_melody_from_midi(midi_data, output_file='output.wav'):
    """MIDIデータからメロディーを再生
    
    Args:
        midi_data: [(note_name, midi_number, beats), ...] のリスト
        output_file: 出力WAVファイル名
    """
    audio_data = np.array([], dtype=np.float32)
    
    for note_name, midi_number, beats in midi_data:
        duration = beats * BEAT_DURATION
        
        if midi_number == 0:  # 休符
            silence = np.zeros(int(SAMPLE_RATE * duration), dtype=np.float32)
            audio_data = np.concatenate([audio_data, silence])
        else:
            frequency = midi_to_frequency(midi_number)
            tone = generate_tone(frequency, duration)
            # エンベロープを追加
            tone = add_envelope(tone)
            audio_data = np.concatenate([audio_data, tone])
    
    # WAVファイルに保存
    with wave.open(output_file, 'w') as wav:
        wav.setnchannels(1)  # モノラル
        wav.setsampwidth(2)   # 16-bit
        wav.setframerate(SAMPLE_RATE)
        # float32からint16に変換
        audio_int16 = np.int16(audio_data * 32767)
        wav.writeframes(audio_int16.tobytes())
    
    print(f"✓ {output_file} を生成しました")
    return output_file

def play_wav_file(filename):
    """WAVファイルを再生"""
    if os.path.exists(filename):
        os.system(f'afplay {filename}')
        print("✓ 再生完了")
    else:
        print(f"エラー: {filename} が見つかりません")

# MIDIデータ: (音名, MIDIナンバー, 拍数)
midi_melody = [
    ('C4', 60, 1),
    ('C4', 60, 1),
    ('G4', 67, 1),
    ('G4', 67, 1),
    ('A4', 69, 1),
    ('A4', 69, 1),
    ('G4', 67, 2),
    ('F4', 65, 1),
    ('F4', 65, 1),
    ('E4', 64, 1),
    ('E4', 64, 1),
    ('D4', 62, 1),
    ('D4', 62, 1),
    ('C4', 60, 2),
    ('G4', 67, 1),
    ('G4', 67, 1),
    ('F4', 65, 1),
    ('F4', 65, 1),
    ('E4', 64, 1),
    ('E4', 64, 1),
    ('D4', 62, 2),
    ('G4', 67, 1),
    ('G4', 67, 1),
    ('F4', 65, 1),
    ('F4', 65, 1),
    ('E4', 64, 1),
    ('E4', 64, 1),
    ('D4', 62, 2),
    ('C4', 60, 1),
    ('C4', 60, 1),
    ('G4', 67, 1),
    ('G4', 67, 1),
    ('A4', 69, 1),
    ('A4', 69, 1),
    ('G4', 67, 2),
    ('F4', 65, 1),
    ('F4', 65, 1),
    ('E4', 64, 1),
    ('E4', 64, 1),
    ('D4', 62, 1),
    ('D4', 62, 1),
    ('C4', 60, 2),
]

if __name__ == '__main__':
    # メロディーをWAVファイルに変換
    output_file = play_melody_from_midi(midi_melody, 'music.wav')
    # WAVファイルを再生
    play_wav_file(output_file)
