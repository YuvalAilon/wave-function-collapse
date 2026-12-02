import numpy as np
from PIL import Image


def load_img_arr(img_path):
    img = Image.open(img_path)
    return np.array(img)

def save_img(arr, img_path):
    new_image = Image.fromarray(arr)
    new_image.save(img_path)

arr = load_img_arr("flowers.png")

for row in range(0, len(arr)):
    for col in range(0, len(arr[0])):
        arr[row][col][0] = 0

save_img(arr, "edited.png")