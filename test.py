import tensorflow as tf
print("TensorFlow版本：", tf.__version__)
print("GPU是否可用：", tf.config.list_physical_devices('GPU'))  # CPU版显示空列表，正常