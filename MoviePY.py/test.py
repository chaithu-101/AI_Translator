from moviepy import VideoFileClip
video = VideoFileClip("videos/input_video.mp4")
print("duration: ",video.duration)
print("width: ",video.w)
print("height: ",video.h)
video.close()