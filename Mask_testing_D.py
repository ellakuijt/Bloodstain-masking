import os
import cv2
from natsort import natsorted
from masking_functions_D import *
import re
import tkinter as tk
from tkinter import filedialog
from DataForR import getdir
import colour


def analyze_image(filename, threshold=130):
    """
    Analyzes the file that is entered. You will have to enter the right control samples and adjust the threshold and
    ratio values so that the right masks are created. Moreover, you need to # the color correction terms if you don't
    use them or enter the right polynomial term if you do.
    """
    control_samples = ['samp12']  # Enter control samples here
    img = cv2.imread(filename)
    img = colour.characterisation.apply_matrix_colour_correction_Cheung2004(
        img / 255, transformation_matrix, 14)  # Enter the right polynomial term
    img = cv2.cvtColor(np.float32(img), cv2.COLOR_BGR2RGB)  # Makes the images floats
    background_mask = img  # Make copies to use
    bloodstain_mask = img
    inner_bloodstain_mask = img
    outer_bloodstain_mask = img
    for sample in control_samples:
        if sample in filename:
            break
    else:
        blur = make_blur(img)
        _, background_mask = divide_mask(img, blur, threshold=0.32, background=True)
        mask, bloodstain_mask = make_bloodstain_mask(img, blur, threshold=0.32)
        mask2, outer_bloodstain_mask = divide_mask(img, blur, threshold=0.32, ratio=0.7)
        mask, inner_bloodstain_mask = divide_mask(img, blur, threshold=0.32, ratio=0.7, inner=True)

    show_image('img', img)
    show_image('BS', bloodstain_mask)
    show_image('BG', background_mask)
    show_image('Outer', outer_bloodstain_mask)
    show_image('Inner', inner_bloodstain_mask)
    return


def inspect_image(chosen_directory, sample_number, number):
    """
    Takes the directory, sample number and nth image and shows all different masks.
    """
    filenames = [file for file in natsorted(os.listdir(chosen_directory)) if
                 file.lower().endswith(('png', 'jpg'))]  # Sorts the directory and grabs the images
    prefix_arrays = {}
    for file_name in filenames:
        match = re.search(r'samp\d{1,2}', file_name)  # Looks for the filenames with the selected sample number
        # Check if the match is found
        if match:
            prefix = match.group(0)
        else:
            print("No match found.")
            continue
        if prefix not in prefix_arrays:
            prefix_arrays[prefix] = []
        prefix_arrays[prefix].append(file_name)
    samp_i_files = prefix_arrays.get(f'samp{sample_number}', [])  # Makes an array with all filenames of the selected sample
    analyze_image(samp_i_files[number])
    return samp_i_files[number]


if __name__ == "__main__":
    # directory = '/home/afmlab/Documents/Joël/Code/variable-volume-2023-11-30'
    transformation_matrix = np.loadtxt('matrix-apr15-2.csv', skiprows=0, delimiter=',')
    root = tk.Tk()
    root.withdraw()
    directory = filedialog.askdirectory()
    if directory:
        os.chdir(directory)
        directory = os.getcwd()
        files = inspect_image(directory, 1, 0)  # Enter the sample number and nth image of that sample
        cv2.waitKey(0)
