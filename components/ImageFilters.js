// ImageFilters.js
import React from 'react';
import { FlatList } from 'react-native';

import FilterItem from './FilterItem';
import ToolLayout from './ToolLayout';
import { useImageTool } from './imageApi';
import styles from './styles';

import previewGrayscale from '../assets/g1.jpg';
import previewSepia from '../assets/s1.jpg';
import previewClarendon from '../assets/c1.jpg';
import previewValencia from '../assets/v1.jpg';
import previewXpro from '../assets/x1.jpg';
import previewLark from '../assets/l1.jpg';
import previewJuno from '../assets/j1.jpg';
import previewGingham from '../assets/g2.jpg';

// `type` is the filter's name on the server (POST /apply_filter).
const filterData = [
  { name: 'G1', type: 'grayscale', previewImage: previewGrayscale },
  { name: 'S1', type: 'sepia', previewImage: previewSepia },
  { name: 'C1', type: 'clarendon', previewImage: previewClarendon },
  { name: 'V1', type: 'valencia', previewImage: previewValencia },
  { name: 'X1', type: 'xpro', previewImage: previewXpro },
  { name: 'L1', type: 'lark', previewImage: previewLark },
  { name: 'J1', type: 'juno', previewImage: previewJuno },
  { name: 'G2', type: 'gingham', previewImage: previewGingham },
];

function ImageFilters() {
  const tool = useImageTool('filtered');

  const applyFilter = (filterType) => tool.run('apply_filter', { filter: filterType });

  return (
    <ToolLayout
      heading="Apply some filters to images"
      tool={tool}
      resultLabel="Filtered"
      controls={
        <FlatList
          horizontal
          data={filterData}
          renderItem={({ item }) => (
            <FilterItem filter={item} onPress={applyFilter} previewImage={item.previewImage} />
          )}
          keyExtractor={(item) => item.type}
          style={styles.filterList}
          contentContainerStyle={styles.filterListContent}
        />
      }
    />
  );
}

export default ImageFilters;
