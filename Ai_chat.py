import pyaudio, time, traceback, wave, uuid, os, boto3, cv2 # openCV-python
from playsound import playsound
from pydub import AudioSegment
from opencc import OpenCC
from openai import OpenAI
from dotenv import load_dotenv
from ultralytics import YOLO


load_dotenv()


def voice(): ## playsound
    print('What a lovely sound ~')
    playsound('https://d3i2i3wop7mzlm.cloudfront.net/github/seawaves.mp3')
    return 'Feel relaxed'


def transcribe_and_s3(audio, words, bucket):  ## transcribe and upload to AWS

    ## 用OpenAI的API做STT的速度及精準度都比免費開源的whisper好太多，30秒音檔10秒內轉譯、上傳s3完畢，且文字正確
    ## 不同種類的 openai https://openai.com/api/pricing/
    ## see Realtime API (Audio API) https://platform.openai.com/docs/guides/speech-to-text

    with open(audio, "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model = "gpt-4o-transcribe", 
            file = audio_file
        )

    # 中文簡轉繁
    converted = OpenCC('s2t').convert(transcription.text)
    print(converted)

    ### txt
    with open(words,'w',encoding='utf-8') as f:
        f.write(converted)

    # upload to AWS

    s3.upload_file(audio, bucket, f'{s3folder}/{audio}')
    s3.upload_file(words, bucket, f'{s3folder}/{words}')

    print('Audio is in your s3 >>',f'https://d3i2i3wop7mzlm.cloudfront.net/{s3folder}/{audio}')
    print('Txt is in your s3 >>',f'https://d3i2i3wop7mzlm.cloudfront.net/{s3folder}/{words}')
    

def SST(): ## record audio, and insert function <transcribe_and_s3>
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 2
    RATE = 44100
    SECONDS = 30

    p = pyaudio.PyAudio()
    stream = p.open(format = FORMAT,
                    channels = CHANNELS,
                    rate = RATE,
                    input = True,
                    frames_per_buffer = CHUNK)
    print('Please strat speaking for 30 seconds now ......')

    ## record frames
    frames = []
    for i in range(int(RATE/CHUNK* SECONDS)):
        data = stream.read(CHUNK)
        frames.append(data)
    
    ## stop recording
    stream.stop_stream()
    stream.close()
    p.terminate

    print('Recording stoped !')

    unique = uuid.uuid1() ## make a UUID based on the host ID and current time
    wavfile, mp3file, txtfile  = f'{unique}.wav', f"{unique}.mp3",f'{unique}.txt'

    # produce wav file
    with wave.open(wavfile,'wb') as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(frames))
        wf.close()

    # convert to mp3
    song = AudioSegment.from_wav(wavfile)      
    song.export(mp3file, format="mp3")
    # delete wav
    while os.path.isfile(mp3file) is not True:
        print('wait')

    transcribe_and_s3(mp3file,txtfile,os.getenv("AWS_BUCKET_NAME")) ## transcribe and upload to AWS

    return '語音與文字上傳完畢'


def human_watch(): ## human detection
    ## open camera
    print('Please wait a few seconds for camera, thank you.')
    # 載入人臉專用預訓練模型（初次執行會自動下載）
    # 註：如果模型名稱在官方庫無直接對應，可先下載點下載 .pt 檔並填入本地路徑
    model = YOLO('yolov12n-face.pt') 

    # 開啟電腦內建視訊鏡頭 (0 通常為預設鏡頭)
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1080)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 960)

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("無法讀取鏡頭畫面")
            break

        # 進行影像推理 (stream=True 可優化連續影格記憶體)
        results = model(frame, stream=True,verbose=False)  # verbose=False 可關閉詳細輸出

        # 繪製偵測結果到畫面上
        for r in results:
            print(f"偵測到 {len(r.boxes)} 張人臉")
            annotated_frame = r.plot()
            
        # 顯示視窗
        cv2.imshow("Ultralytics Face Detection", annotated_frame)
        cv2.waitKey(1)
        # 手動關閉視窗即可退出
        if cv2.getWindowProperty('Ultralytics Face Detection', cv2.WND_PROP_VISIBLE) < 1:
            print("ALL WINDOWS ARE CLOSED")
            break

    # 釋放資源
    cap.release()
    cv2.destroyAllWindows()



A_tool = {
    "type": "function",
    "name": "voice",
    "description": "Play sound or make some voice."
}
B_tool = {
    "type": "function",
    "name": "SST",
    "description": "Speech To Text, transcribing audio to words"
}
C_tool = {
    "type": "function",
    "name": "human_watch",
    "description": "detection of the number of human beings"

}

def call_function(name): ## execute the function that Ai decide
    if name == "voice":
        return voice()
    if name == "SST":
        return SST()
    if name == 'human_watch':
        return human_watch()


def confirm_box(bucket): # confirm an ai folder is None or not, If not, create a new one.
    global s3folder
    paginator = s3.get_paginator('list_objects_v2')
    folder_names = set()  # containing the current folders' name
    for page in paginator.paginate(Bucket=bucket, Prefix='', Delimiter='/'):
        # page is a dictionary , the key 'CommonPrefixes' contains current folder's name
        if 'CommonPrefixes' in page:
            for prefix in page['CommonPrefixes']:
                folder_names.add(prefix['Prefix'])

    # create folder for my uploaded files
    s3folder = 'ai_pam'
    if s3folder + '/' not in folder_names:
        s3.put_object(Bucket=bucket, Key= s3folder + '/')


def receive(): ## python receive audio commands from users 5 seconds a time
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 2
    RATE = 44100
    SECONDS = 7

    p = pyaudio.PyAudio()
    stream = p.open(format = FORMAT,
                    channels = CHANNELS,
                    rate = RATE,
                    input = True,
                    frames_per_buffer = CHUNK)
    print('Talk to AI within this 7 seconds ......')

    frames = []
    for i in range(int(RATE/CHUNK* SECONDS)):
        data = stream.read(CHUNK)
        frames.append(data)
    
    stream.stop_stream()
    stream.close()
    p.terminate

    print('Stop giving command !')

    t = time.localtime()
    year, mon, day, hour, minute, sec = t.tm_year, t.tm_mon, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec

    cmdwv = f"{year}{mon:02d}{day:02d}_{hour:02d}{minute:02d}{sec:02d}.wav"

    # produce command's  wav file
    with wave.open(cmdwv,'wb') as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(frames))
        wf.close()

    ## request STT to ai
    ## see Realtime API (Audio API) https://platform.openai.com/docs/guides/speech-to-text

    with open(cmdwv, "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model = "gpt-4o-transcribe", 
            file = audio_file
        )

    # 中文簡轉繁
    user_cmd = OpenCC('s2t').convert(transcription.text)
    print("Your command is >>",user_cmd)
    return user_cmd


## create AWS storage instance
s3 = boto3.client("s3",
        aws_access_key_id = os.getenv("AWS_ACCESS_KEY"),
        aws_secret_access_key = os.getenv("AWS_SECRET_KEY")
    )

## confirm AWS folder is None or not.
confirm_box(os.getenv("AWS_BUCKET_NAME"))

## create AI instance
client = OpenAI(
        api_key = os.getenv("OPENAI_API_KEY"),
    )


while True:
    print('===== Asking OpenAI =====')
    try:
        content = receive()
        ## AI choose a right function to response
        ## see response API https://platform.openai.com/docs/api-reference/responses

        response = client.responses.create(
            model="gpt-4.1",
            input=[{"role": "user", "content": content}],
            tools = [A_tool,B_tool, C_tool]
        )
        # response.output is a list, one element inside
        for tool_call in response.output:
            if tool_call.type == "function_call":
                call_function(tool_call.name) 
            elif tool_call.type == "message":
                print('>>',response.output_text)
            else:
                print('Somethong goes wrong >',tool_call)
    except KeyboardInterrupt:
        print('Bye Bye !')
        break
    except:
        print(traceback.format_exc())
    finally:
        for i in os.listdir():
            os.remove(i) if i.endswith('.wav') or i.endswith('.mp3') or i.endswith('.txt') else False


