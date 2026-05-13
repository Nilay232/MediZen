import { TextRecognition } from '@react-native-ml-kit/text-recognition';

export const extractMedicinesFromImage = async (imagePath: string) => {
  const result = await TextRecognition.recognize(imagePath);
  const fullText = result.text;
  // same regex parsing as backend
  const medicines = [];
  const pattern = /([A-Za-z]+)\s+(\d+(?:\.\d+)?)\s*(mg|mcg|g|ml)/gi;
  let match;
  while ((match = pattern.exec(fullText)) !== null) {
    medicines.push({
      name: match[1].charAt(0).toUpperCase() + match[1].slice(1),
      dosage: `${match[2]} ${match[3]}`,
    });
  }
  return medicines;
};