# AIoT
## Description
Welcome to my project ! This is an AI robot allowing you to realise 3 functions such as playing the sound, speech to text, detecting the number of human beings through your command of voice. This application can only be executed in the __Windows__ OS with the environment of __Python3.11__ . I promise you'll find it very interesting and comprehend how formidable AI's power is. 
## Motivation
I'm curious about the achievement that AI can fulfil, and I'm also eager to apply new technologies to my project to upgrade my capacity of software engineering. 
## OpenAI
#### Audio API
The transcriptions API, belonging to audio API, takes as input the audio file you want to transcribe and the desired output file format for the transcription of the audio. It utilises the LLM model, GPT-4o. 
```
client = OpenAI(api_key = os.getenv("OPENAI_API_KEY"))
with open(audio, "rb") as audio_file:
    transcription = client.audio.transcriptions.create(
        model = "gpt-4o-transcribe", 
        file = audio_file
    )
print(transcription.text)
```
#### Response API
OpenAI's most advanced interface for generating model responses. Supports text and image inputs, and text outputs. Allow the model access to data using function calling. It exerts the brand-new LLM model, GPT-4.1, which was just launched in April, 2025 and outperforms GPT-4o. With this new model, OpenAI can decide which function should be called based on the content of input.
```
client = OpenAI(api_key = os.getenv("OPENAI_API_KEY"))
response = client.responses.create(
    model="gpt-4.1",
    input=[{"role": "user", "content": content}],
    tools = [A_tool,B_tool, C_tool]
)
print(response.output_text)
```
## Setting up Environment
### Windows OS
Activating microphones,speakers and cameras in Windows operating system. 
### AWS s3
Making use of the Cloud Storage to save audio files and text files, such as AWS s3.
### Anaconda Distribution
Installing Anaconda Distribution on Windows with a graphical installer on its official website.
### Python 3.11.0
Creating the virtual environment with __Python 3.11.0__ so that _tensorflow_ can be installed successfully.
```
conda create -y -n openai python=3.11
```
### Clone this project on your computer
Going to the AIoT project.
```
git clone https://github.com/alemapnil/AIoT.git
```
### script.bat
Executing the script.bat to activate the virtual environment and install relevant packages.
```
script.bat
```
## Packages
#### playsound
Playing the sound from speakers in your computers.
#### pyaudio, pydub, boto3
Recording and producing audio file with _pyaudio_.

Converting audio format with _pydub_ from .wav to .mp3 owing to smaller size of .mp3, resulting in faster transmission to AWS.

Creating the folder in AWS storage and uploading the files to it with _boto3_.
#### openCV-python, YOLO
Opening the camera embedded in your computers and showing the video of objects in front of screen with _openCV-python_.

Detecting the number of human faces in the video with the algorithm model _YOLO_.
## How to Use the App?
Please talk to AI your request within a short period of time when you see the below sentence.
> Talk to AI within this 7 seconds ......

AI will operate the functions I designing if you say something about making some noise, STT or detecting the number of human beings. 
If you'd like to close the camera poping up, just hit its **close button** with mouse.
If you want to terminate the application, press the key causing the error of **KeyboardInterrupt**.

https://github.com/user-attachments/assets/a205be49-9e25-4a0e-87cf-716ed5ce220c
