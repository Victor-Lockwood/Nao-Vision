from PIL import Image
import vision_definitions
import numpy as np

class NaoImage:
    """
    Object containing Nao image information.
    We could access the image data directly where needed, but this makes everything
    clear and readable.
    """
    def __init__(self, image_array):
        """
        Pull out all the image information.  Most of it isn't used, but you never know.
        :param image_array: The array of all the image info.
        """
        self.width = image_array[0]
        self.height = image_array[1]
        self.num_layers = image_array[2]
        self.colorspace = image_array[3]
        self.timestamp_seconds = image_array[4]
        self.timestamp_microseconds = image_array[5]
        self.image_data = image_array[6] # from the docs: "binary array of size height * width * nblayers containing image data."
        self.camera_id = image_array[7] #0 = top, 1 = bottom
        # Angles are in radians
        self.left_angle = image_array[8]
        self.top_angle = image_array[9]
        self.right_angle = image_array[10]
        self.bottom_angle = image_array[11]
        self.image = None


    def get_image_data(self):
        """
        Simply return the image data alone.
        :return:
        """
        return self.image_data

    def get_image_for_cv2(self):
        """
        Format the image data as a numpy array for CV2.
        :return: The transformed image data.
        """
        array = np.frombuffer(self.image_data, np.uint8)
        return array.reshape(self.height, self.width, 3) # 3 for 3 channels

    def get_image_pillow(self, save=True, show=False, file_name="image"):
        """
        Get the image as a viewable Pillow image.  Not used, but included in the code as an option for use.
        TODO: Mostly untested.
        :param save: Whether to save the image to disk.
        :param show: Whether to display the image.
        :param file_name: Filename of the image.  Will be postpended with the timestamp in seconds.
        :return: The Pillow image.
        """

        if self.colorspace == vision_definitions.kRGBColorSpace:
            self.image = Image.frombytes("RGB", (self.width, self.height), self.image_data)
        elif self.colorspace == vision_definitions.kBGRColorSpace:
            self.image = Image.frombytes("BGR", (self.width, self.height), self.image_data)
        else:
            print("Unhandled image type.  Please use RGB or BGR.")
            return None

        if save:
            if self.image.mode != "RGB":
                self.image = self.image.convert("RGB")

            self.image.save(f"{file_name}_{self.timestamp_seconds}.jpg", "JPEG")

        if show:
            self.image.show()

        return self.image
