import numpy as np
import cv2
from flask import Flask, request, jsonify, send_file
import os
import requests
import tempfile

app = Flask(__name__)

"""
@app.route('/process_image', methods=['POST'])
def process_image():

        # Receive the image from the React Native app
        image = request.files['image']
        print(image.filename)

        if not image:
            return jsonify({'error': 'No image provided'})

        # Get the filename as a string
        filename = image.filename

        # Read the image
        image_data = image.read()
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # covert the BGR image to an YCbCr image
        y_cb_cr_img = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)

        # copy the image to create a binary mask later
        binary_mask = np.copy(y_cb_cr_img)

        # get mean value of the pixels in Y plane
        y_mean = np.mean(cv2.split(y_cb_cr_img)[0])

        # get standard deviation of channel in Y plane
        y_std = np.std(cv2.split(y_cb_cr_img)[0])

        # classify pixels as shadow and non-shadow pixels
        for i in range(y_cb_cr_img.shape[0]):
            for j in range(y_cb_cr_img.shape[1]):

                if y_cb_cr_img[i, j, 0] < y_mean - (y_std / 3):
                    # paint it white (shadow)
                    binary_mask[i, j] = [255, 255, 255]
                else:
                    # paint it black (non-shadow)
                    binary_mask[i, j] = [0, 0, 0]

        # Using morphological operation
        # The misclassified pixels are
        # removed using dilation followed by erosion.
        kernel = np.ones((5, 5), np.uint8)
        erosion = cv2.erode(binary_mask, kernel, iterations=1)

        # sum of pixel intensities in the lit areas
        spi_la = 0

        # sum of pixel intensities in the shadow
        spi_s = 0

        # number of pixels in the lit areas
        n_la = 0

        # number of pixels in the shadow
        n_s = 0

        # get sum of pixel intensities in the lit areas
        # and sum of pixel intensities in the shadow
        for i in range(y_cb_cr_img.shape[0]):
            for j in range(y_cb_cr_img.shape[1]):
                if erosion[i, j, 0] == 0 and erosion[i, j, 1] == 0 and erosion[i, j, 2] == 0:
                    spi_la = spi_la + y_cb_cr_img[i, j, 0]
                    n_la += 1
                else:
                    spi_s = spi_s + y_cb_cr_img[i, j, 0]
                    n_s += 1

        # get the average pixel intensities in the lit areas
        average_ld = spi_la / n_la

        # get the average pixel intensities in the shadow
        average_le = spi_s / n_s

        # difference of the pixel intensities in the shadow and lit areas
        i_diff = average_ld - average_le

        # get the ratio between average shadow pixels and average lit pixels
        ratio_as_al = average_ld / average_le

        # added these difference
        for i in range(y_cb_cr_img.shape[0]):
            for j in range(y_cb_cr_img.shape[1]):
                if erosion[i, j, 0] == 255 and erosion[i, j, 1] == 255 and erosion[i, j, 2] == 255:

                    y_cb_cr_img[i, j] = [y_cb_cr_img[i, j, 0] + i_diff, y_cb_cr_img[i, j, 1] + ratio_as_al,
                                        y_cb_cr_img[i, j, 2] + ratio_as_al]

        # covert the YCbCr image to the BGR image
        final_image = cv2.cvtColor(y_cb_cr_img, cv2.COLOR_YCR_CB2BGR)

        # Covert the BGR image to a response format (e.g., JPEG)
        retval, buffer = cv2.imencode('.jpg', final_image)
        response_image = buffer.tobytes()

        # Send the processed image back to the app
        return  response_image
"""
def generate_temp_file_path(filename):
    temp_dir = tempfile.gettempdir()  # Get the system's temporary directory
    return os.path.join(temp_dir, filename)

REMOVE_BG_API_KEY = 'SRzTixPNp5KCMTxe834KRR6B'

# Define the route for uploading and processing images
@app.route('/remove_bg', methods=['POST'])
def remove_bg():

        # Get the uploaded image
        image = request.files['image']
        print(image.filename)

            # Prepare headers for the remove.bg API request
        headers = {
            'X-API-Key': REMOVE_BG_API_KEY,
        }

        # Prepare the image file to be sent
        files = {'image_file': ('image', image.read(), 'image/jpeg')}

        # Send the request to remove.bg
        response = requests.post('https://api.remove.bg/v1.0/removebg', headers=headers, files=files)

            
        if response.status_code == 200:
            # Generate a unique temporary file path
            output_path = generate_temp_file_path('output.jpg')

            # Save the resulting image to the temporary file path
            with open(output_path, 'wb') as output_image:
                output_image.write(response.content)

            # Return the processed image as a file attachment
            return send_file(
                output_path,
                mimetype='image/jpeg',
                as_attachment=True,
                download_name='output.jpg'
            )

        else:
            return jsonify({'error': 'Failed to remove background. Check your API key or image.'}), 400
        

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)