// FilterItem.js
import React from 'react';
import { TouchableOpacity, Text, Image } from 'react-native';
import PropTypes from 'prop-types';
import styles from './styles';

const FilterItem = ({ filter, onPress, previewImage }) => (
  <TouchableOpacity
    onPress={() => onPress(filter.type)}
    style={styles.filterButton}
    accessibilityLabel={`${filter.type} filter`}
  >
    <Text style={styles.filterButtonText}>{filter.name}</Text>
    <Image
      source={previewImage} // Use the specific preview image for each filter
      style={styles.filterPreviewImage}
    />
  </TouchableOpacity>
);

FilterItem.propTypes = {
  filter: PropTypes.shape({
    name: PropTypes.string.isRequired,
    type: PropTypes.string.isRequired,
  }).isRequired,
  onPress: PropTypes.func.isRequired,
  // A bundled image: a number on phones, an object or a URL in the browser.
  previewImage: PropTypes.oneOfType([PropTypes.number, PropTypes.object, PropTypes.string])
    .isRequired,
};

export default FilterItem;
