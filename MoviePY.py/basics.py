from moviepy import VideoFileClip,AudioFileClip,concatenate_videoclips
from PIL import Image
video = VideoFileClip("videos/input_video.mp4")
clip = video.subclipped(0,30)
#saving sub part of video
'''clip  = video.subclipped(0,10)
clip.write_videofile("output/clip30sec.mp4")'''
#resizing video
'''clip = video.resized(width=640)
clip.write_videofile("output/resized_video.mp4")'''
#changing speed of video
'''clip = video.with_speed_scaled(2)
clip.write_videofile("output2/2x_video.mp4")'''
#Replace original audio with translated audio
'''new_audio = AudioFileClip('audio/silence.mp3')
clip = video.with_audio(new_audio)
clip.write_videofile('output2/dubbed_video.mp4')'''
## muted video
'''clip = video.without_audio()
clip.write_videofile('output2/muted_video.mp4')'''
#Export settings
'''video.write_videofile(
    "output/clip.mp4",
    codec="libx264",
    audio_codec="aac"
)'''
#FPS-Frames Per Second
'''print('FPS -',video.fps)
clip.write_videofile('output2/fps_change.mp4',codec = "libx264",audio_codec='aac',fps=30)'''
#Preview clip(without saving the video)
#clip.preview()
#Frame working
'''frame = clip.get_frame(5)
print(frame.shape)'''
#Extract a frame and save it as an image
'''frame = clip.get_frame(22)
image = Image.fromarray(frame)
image.save('output2/frame_22.jpg')'''
#Audio Properties 
'''audio = clip.audio
print("Audio duration:", audio.duration)
print("Audio FPS:", audio.fps)
print("Number of channels:",audio.nchannels)'''
#Volume  
'''louder = clip.with_volume_scaled(2)
louder.write_videofile('output2/louder_video.mp4')'''
#Concatenate Clips
'''clip2 = video.subclipped(30,31)
final = concatenate_videoclips([clip1,clip2])
final.write_videofile('output2/concatenated_videoclip.mp4')'''
video.close()
clip.close()