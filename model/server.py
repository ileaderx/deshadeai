import numpy as np
import cv2
from flask import Flask, request, jsonify, send_file
import os
import requests
import tempfile
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image as keras_image
from tensorflow.keras.applications.vgg16 import preprocess_input
import tensorflow as tf
import io
import base64
from io import BytesIO
from PIL import Image, ImageFilter, ImageEnhance

app = Flask(__name__)



shadow_model = load_model('D:/remove-shadow/deshadeai/model/model_0026604.h5')

@app.route('/remove_shadow', methods=['POST'])
def remove_shadow():
    # Get the uploaded image
    image = request.files['image']

    # Load and preprocess the image for Pix2Pix model
    img = keras_image.load_img(io.BytesIO(image.read()), target_size=(256, 256))
    img_array = keras_image.img_to_array(img)

    # Ensure the input size matches the model's expectations
    # You may need to resize or crop the image accordingly

    # Scale to the expected range
    img_array = (img_array - 127.5) / 127.5

    # Use the pre-trained Pix2Pix-style model to predict the background removal
    processed_image = shadow_model.predict(np.expand_dims(img_array, axis=0))

    # Rescale the output to the original pixel range
    processed_image = (processed_image[0] + 1) * 127.5

    # Convert the result to a PIL Image
    result_image = Image.fromarray(processed_image.astype(np.uint8))

    # Save the resulting image to the temporary file path
    output_path = generate_temp_file_path('output.png')
    result_image.save(output_path)

    # Return the processed image as a file attachment
    return send_file(
        output_path,
        mimetype='image/png',
        as_attachment=True,
        download_name='output.png'
    )




def generate_temp_file_path(filename):
    temp_dir = tempfile.gettempdir()  # Get the system's temporary directory
    return os.path.join(temp_dir, filename)


pix2pix_model = load_model('D:/remove-shadow/deshadeai/model/model_009344.h5')


@app.route('/remove_bg', methods=['POST'])
def remove_bg():
    # Get the uploaded image
    image = request.files['image']

    # Load and preprocess the image for Pix2Pix model
    img = keras_image.load_img(io.BytesIO(
        image.read()), target_size=(256, 256))
    img_array = keras_image.img_to_array(img)
    img_array = (img_array - 127.5) / 127.5  # Scale to [-1, 1]

    # Use your pre-trained Pix2Pix-style model to predict the background removal
    processed_image = pix2pix_model.predict(np.expand_dims(img_array, axis=0))

    processed_image = (processed_image[0] + 1) * 127.5

    # Convert the result to a PIL Image
    result_image = Image.fromarray(processed_image.astype(np.uint8))

    # Save the resulting image to the temporary file path
    output_path = generate_temp_file_path('output.png')
    result_image.save(output_path)

    # Return the processed image as a file attachment
    return send_file(
        output_path,
        mimetype='image/png',
        as_attachment=True,
        download_name='output.png'
    ) 


@app.route('/adjust_image', methods=['POST'])
def adjust_image():
    try:
        # Receive brightness and contrast values from the React Native app
        brightness = int(request.form['brightness'])
        contrast = float(request.form['contrast'])
        print(brightness)
        print(contrast)
        
        # Load the processed image saved by Pix2Pix or any other processing
        processed_image_path = generate_temp_file_path('output.jpg')

        # Assuming the image is sent as a file in the request
        image = request.files['image']

        # Save the received image temporarily
        image_path = generate_temp_file_path('input_image.jpg')
        image.save(image_path)

        # Read the image using OpenCV in BGR color space
        img = cv2.imread(image_path)

        # Revert to the original image if both brightness and contrast are set to 0
        if brightness == 0 and contrast == 0:
            adjusted_img_rgb = img
        else:
            # Adjust brightness and contrast
            adjusted_img_rgb = adjust_brightness_contrast(img, brightness, contrast)

        # Save the adjusted image temporarily
        adjusted_image_path = generate_temp_file_path('adjusted_image.jpg')
        cv2.imwrite(adjusted_image_path, adjusted_img_rgb)
        #print(adjusted_img_rgb)

        # Provide the link to the adjusted image in the JSON response
        return send_file(
            adjusted_image_path,
            mimetype='image/jpg',
            as_attachment=True,
            download_name='adjusted_image.jpg'
        )

    except Exception as e:
        return jsonify({'error': str(e)})



def adjust_brightness_contrast(image, brightness, contrast):
    # Adjust brightness and contrast directly on the uint8 image array
    adjusted_image = cv2.convertScaleAbs(image, alpha=float(1.0 + (contrast / 100.0)), beta=(brightness * -1))
    
    return adjusted_image

def apply_sepia(image):
    width, height = image.size

    pixels = image.load()

    for i in range(width):
        for j in range(height):
            r, g, b = pixels[i, j]

            tr = int(0.393 * r + 0.769 * g + 0.189 * b)
            tg = int(0.349 * r + 0.686 * g + 0.168 * b)
            tb = int(0.272 * r + 0.534 * g + 0.131 * b)

            pixels[i, j] = (min(tr, 255), min(tg, 255), min(tb, 255))

    return image

def apply_clarendon_filter(image):
    contrast = ImageEnhance.Contrast(image)
    image = contrast.enhance(1.5)

    r, g, b = image.split()
    image = Image.merge('RGB', (r.point(lambda i: i * 1.5), g, b.point(lambda i: i * 0.7)))

    return image

def apply_valencia_filter(image):
    # Increase saturation
    saturation = ImageEnhance.Color(image)
    image = saturation.enhance(1.5)

    # Add warm tone
    r, g, b = image.split()
    image = Image.merge('RGB', (r.point(lambda i: i * 1.2), g, b.point(lambda i: i * 0.8)))

    return image

def apply_xpro_ii_filter(image):
    # Increase contrast
    contrast = ImageEnhance.Contrast(image)
    image = contrast.enhance(1.5)

    # Add a warm tone
    r, g, b = image.split()
    image = Image.merge('RGB', (r.point(lambda i: i * 1.2), g.point(lambda i: i * 0.9), b.point(lambda i: i * 0.7)))

    return image

def apply_lark_filter(image):
    # Increase contrast
    contrast = ImageEnhance.Contrast(image)
    image = contrast.enhance(1.3)

    # Add a bluish tone
    r, g, b = image.split()
    image = Image.merge('RGB', (r.point(lambda i: i * 1.1), g.point(lambda i: i * 1.1), b.point(lambda i: i * 1.3)))

    return image

def apply_juno_filter(image):
    # Increase contrast
    contrast = ImageEnhance.Contrast(image)
    image = contrast.enhance(1.4)

    # Add a warm and slightly pinkish tone
    r, g, b = image.split()
    image = Image.merge('RGB', (r.point(lambda i: i * 1.3), g.point(lambda i: i * 1.1), b.point(lambda i: i * 0.9)))

    return image

def apply_gingham_filter(image):
    # Decrease contrast
    contrast = ImageEnhance.Contrast(image)
    image = contrast.enhance(0.8)

    # Add a bluish-grayish tone
    r, g, b = image.split()
    image = Image.merge('RGB', (r.point(lambda i: i * 0.9), g.point(lambda i: i * 1.1), b.point(lambda i: i * 1.3)))

    return image


@app.route('/apply_filter', methods=['POST'])
def apply_filter():
    try:
        filter_name = request.form.get('filter')
        image_data = request.files['image'].read()

        image = Image.open(io.BytesIO(image_data))

        if filter_name == 'grayscale':
            image = image.convert('L')
            
        elif filter_name == 'sepia':
            image = apply_sepia(image)

        elif filter_name == 'clarendon':
            image = apply_clarendon_filter(image)

        elif filter_name == 'valencia':
            image = apply_valencia_filter(image)

        elif filter_name == 'xpro':
            image = apply_xpro_ii_filter(image)

        elif filter_name == 'lark':
            image = apply_lark_filter(image)

        elif filter_name == 'juno':
            image = apply_juno_filter(image)

        elif filter_name == 'gingham':
            image = apply_gingham_filter(image)

        # Initialize the output_buffer before the try block
        output_buffer = io.BytesIO()

        # Save the processed image to the output_buffer
        image.save(output_buffer, format='JPEG')
        output_buffer.seek(0)

        return send_file(output_buffer, mimetype='image/jpeg', as_attachment=True, download_name='processed_image.jpg')
    except Exception as e:
        print(e)
        return 'Error processing image', 500



if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
