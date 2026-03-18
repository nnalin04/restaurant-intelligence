import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
  Alert,
  ActivityIndicator,
  Image,
  Switch,
} from 'react-native';
import axios from 'axios';
import Constants from 'expo-constants';
import * as ImagePicker from 'expo-image-picker';
import { Picker } from '@react-native-picker/picker';
import { Ionicons } from '@expo/vector-icons';

const API_URL = Constants.expoConfig?.extra?.EXPO_PUBLIC_BACKEND_URL || process.env.EXPO_PUBLIC_BACKEND_URL;

export default function AddExpense() {
  const [amount, setAmount] = useState('');
  const [category, setCategory] = useState('Food');
  const [vendor, setVendor] = useState('');
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [description, setDescription] = useState('');
  const [image, setImage] = useState<string | null>(null);
  const [categories, setCategories] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [processingImage, setProcessingImage] = useState(false);
  const [aiProviders, setAiProviders] = useState<string[]>([]);
  const [defaultProvider, setDefaultProvider] = useState<string>('auto');
  const [selectedProvider, setSelectedProvider] = useState<string>('auto');
  const [autoCreate, setAutoCreate] = useState(true);
  const [autoSaved, setAutoSaved] = useState(false);
  const [autoSavedId, setAutoSavedId] = useState<string | null>(null);
  const [lineItems, setLineItems] = useState<any[]>([]);
  const [aiConfidence, setAiConfidence] = useState<number | null>(null);

  useEffect(() => {
    fetchCategories();
    fetchProviders();
    requestPermissions();
  }, []);

  async function requestPermissions() {
    const { status } = await ImagePicker.requestCameraPermissionsAsync();
    if (status !== 'granted') {
      Alert.alert('Permission required', 'Camera permission is needed to scan receipts');
    }
  }

  async function fetchCategories() {
    try {
      const response = await axios.get(`${API_URL}/api/categories`);
      const categoryNames = response.data.map((cat: any) => cat.name);
      setCategories(categoryNames);
      if (categoryNames.length > 0) {
        setCategory(categoryNames[0]);
      }
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  }

  async function fetchProviders() {
    try {
      const response = await axios.get(`${API_URL}/api/ai/providers`);
      const providers = response.data?.providers || [];
      const defaultValue = response.data?.default || 'auto';
      setAiProviders(providers);
      setDefaultProvider(defaultValue);
      setSelectedProvider('auto');
    } catch (error) {
      console.error('Error fetching AI providers:', error);
    }
  }

  async function pickImage(fromCamera: boolean) {
    try {
      const result = fromCamera
        ? await ImagePicker.launchCameraAsync({
            mediaTypes: ImagePicker.MediaTypeOptions.Images,
            allowsEditing: true,
            quality: 0.5,
            base64: true,
          })
        : await ImagePicker.launchImageLibraryAsync({
            mediaTypes: ImagePicker.MediaTypeOptions.Images,
            allowsEditing: true,
            quality: 0.5,
            base64: true,
          });

      if (!result.canceled && result.assets[0].base64) {
        const base64 = result.assets[0].base64;
        setImage(base64);
        setAutoSaved(false);
        setAutoSavedId(null);
        await processReceiptWithAI(base64);
      }
    } catch (error) {
      console.error('Error picking image:', error);
      Alert.alert('Error', 'Failed to pick image');
    }
  }

  async function processReceiptWithAI(imageBase64: string) {
    setProcessingImage(true);
    try {
      const payload: any = {
        image_base64: imageBase64,
        auto_create: autoCreate,
      };
      if (selectedProvider && selectedProvider !== 'auto') {
        payload.provider = selectedProvider;
      }

      const response = await axios.post(`${API_URL}/api/ai/process-receipt`, payload);

      const data = response.data;
      if (data.amount) setAmount(data.amount.toString());
      if (data.vendor) setVendor(data.vendor);
      if (data.date) setDate(data.date);
      if (data.category) setCategory(data.category);
      if (data.description) setDescription(data.description);
      setLineItems(Array.isArray(data.line_items) ? data.line_items : []);
      setAiConfidence(typeof data.confidence === 'number' ? data.confidence : null);

      if (autoCreate && data.created) {
        setAutoSaved(true);
        setAutoSavedId(data.created_expense_id || null);
        Alert.alert('Saved', 'Expense was auto-saved from the image.');
        return;
      }

      if (autoCreate && data.created === false) {
        Alert.alert('AI Processing', 'Auto-save skipped because required fields are missing. Please review and save manually.');
      } else {
        Alert.alert('Success', `AI processed receipt with ${(data.confidence * 100).toFixed(0)}% confidence`);
      }
    } catch (error) {
      console.error('Error processing receipt:', error);
      Alert.alert('AI Processing', 'Could not process receipt automatically. Please enter details manually.');
    } finally {
      setProcessingImage(false);
    }
  }

  async function handleSubmit() {
    if (autoSaved) {
      Alert.alert('Already saved', 'This expense was already auto-saved from the image.');
      return;
    }

    if (!amount || !category || !date) {
      Alert.alert('Error', 'Please fill in required fields (amount, category, date)');
      return;
    }

    setLoading(true);
    try {
      await axios.post(`${API_URL}/api/expenses`, {
        amount: parseFloat(amount),
        category,
        vendor: vendor || null,
        date,
        description: description || null,
        image_base64: image || null,
        raw_input_type: image ? 'image' : 'text',
        ai_confidence: aiConfidence ?? null,
        line_items: lineItems.length > 0 ? lineItems : null,
      });

      Alert.alert('Success', 'Expense added successfully');
      // Reset form
      setAmount('');
      setVendor('');
      setDescription('');
      setImage(null);
      setDate(new Date().toISOString().split('T')[0]);
      setLineItems([]);
      setAiConfidence(null);
      setAutoSaved(false);
      setAutoSavedId(null);
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to add expense');
    } finally {
      setLoading(false);
    }
  }

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView contentContainerStyle={styles.scrollContent}>
        <View style={styles.content}>
          <Text style={styles.title}>Add New Expense</Text>

          {/* Image Upload Section */}
          <View style={styles.imageSection}>
            <Text style={styles.label}>Scan Receipt (AI Powered)</Text>
            <View style={styles.aiOptions}>
              <Text style={styles.label}>AI Provider</Text>
              <View style={styles.pickerContainer}>
                <Picker
                  selectedValue={selectedProvider}
                  onValueChange={(value) => setSelectedProvider(value)}
                >
                  <Picker.Item label={`Auto (${defaultProvider})`} value="auto" />
                  {aiProviders.map((provider) => (
                    <Picker.Item key={provider} label={provider} value={provider} />
                  ))}
                </Picker>
              </View>

              <View style={styles.toggleRow}>
                <Text style={styles.toggleLabel}>Auto-save to database</Text>
                <Switch value={autoCreate} onValueChange={setAutoCreate} />
              </View>

              {autoSaved && (
                <Text style={styles.savedNote}>
                  Saved as expense {autoSavedId ? `(${autoSavedId.slice(0, 8)}...)` : ''}. You can edit it in History.
                </Text>
              )}
            </View>
            <View style={styles.imageButtons}>
              <TouchableOpacity
                style={styles.imageButton}
                onPress={() => pickImage(true)}
                disabled={processingImage}
              >
                <Ionicons name="camera" size={24} color="#2563eb" />
                <Text style={styles.imageButtonText}>Camera</Text>
              </TouchableOpacity>

              <TouchableOpacity
                style={styles.imageButton}
                onPress={() => pickImage(false)}
                disabled={processingImage}
              >
                <Ionicons name="images" size={24} color="#2563eb" />
                <Text style={styles.imageButtonText}>Gallery</Text>
              </TouchableOpacity>
            </View>

            {processingImage && (
              <View style={styles.processingContainer}>
                <ActivityIndicator color="#2563eb" />
                <Text style={styles.processingText}>Processing with AI...</Text>
              </View>
            )}

            {image && (
              <View style={styles.imagePreview}>
                <Image
                  source={{ uri: `data:image/jpeg;base64,${image}` }}
                  style={styles.previewImage}
                />
              </View>
            )}
          </View>

          {/* Manual Input Fields */}
          <View style={styles.formSection}>
            <Text style={styles.label}>Amount *</Text>
            <TextInput
              style={styles.input}
              placeholder="Enter amount"
              value={amount}
              onChangeText={setAmount}
              keyboardType="decimal-pad"
            />

            <Text style={styles.label}>Category *</Text>
            <View style={styles.pickerContainer}>
              <Picker
                selectedValue={category}
                onValueChange={(value) => setCategory(value)}
              >
                {categories.map((cat) => (
                  <Picker.Item key={cat} label={cat} value={cat} />
                ))}
              </Picker>
            </View>

            <Text style={styles.label}>Vendor</Text>
            <TextInput
              style={styles.input}
              placeholder="Enter vendor name"
              value={vendor}
              onChangeText={setVendor}
            />

            <Text style={styles.label}>Date *</Text>
            <TextInput
              style={styles.input}
              placeholder="YYYY-MM-DD"
              value={date}
              onChangeText={setDate}
            />

            <Text style={styles.label}>Description</Text>
            <TextInput
              style={[styles.input, styles.textArea]}
              placeholder="Enter description"
              value={description}
              onChangeText={setDescription}
              multiline
              numberOfLines={3}
            />
          </View>

          <TouchableOpacity
            style={[styles.submitButton, loading && styles.buttonDisabled]}
            onPress={handleSubmit}
            disabled={loading || autoSaved}
          >
            {loading ? (
              <ActivityIndicator color="#fff" />
            ) : (
              <Text style={styles.submitButtonText}>
                {autoSaved ? 'Saved' : 'Add Expense'}
              </Text>
            )}
          </TouchableOpacity>

          {autoSaved && (
            <TouchableOpacity
              style={styles.secondaryButton}
              onPress={() => {
                setAmount('');
                setVendor('');
                setDescription('');
                setImage(null);
                setDate(new Date().toISOString().split('T')[0]);
                setLineItems([]);
                setAiConfidence(null);
                setAutoSaved(false);
                setAutoSavedId(null);
              }}
            >
              <Text style={styles.secondaryButtonText}>Add Another Expense</Text>
            </TouchableOpacity>
          )}
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  scrollContent: {
    flexGrow: 1,
  },
  content: {
    padding: 16,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 24,
  },
  imageSection: {
    marginBottom: 24,
  },
  aiOptions: {
    backgroundColor: '#f1f5f9',
    borderRadius: 12,
    padding: 12,
    marginBottom: 12,
  },
  toggleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginTop: 8,
  },
  toggleLabel: {
    fontSize: 14,
    color: '#0f172a',
    fontWeight: '500',
  },
  savedNote: {
    marginTop: 8,
    fontSize: 12,
    color: '#0f766e',
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 8,
  },
  imageButtons: {
    flexDirection: 'row',
    gap: 12,
  },
  imageButton: {
    flex: 1,
    backgroundColor: '#fff',
    borderWidth: 2,
    borderColor: '#2563eb',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    justifyContent: 'center',
  },
  imageButtonText: {
    color: '#2563eb',
    fontSize: 14,
    fontWeight: '600',
    marginTop: 8,
  },
  processingContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    marginTop: 16,
    padding: 16,
    backgroundColor: '#dbeafe',
    borderRadius: 8,
  },
  processingText: {
    marginLeft: 12,
    color: '#1e40af',
    fontWeight: '600',
  },
  imagePreview: {
    marginTop: 16,
    borderRadius: 8,
    overflow: 'hidden',
  },
  previewImage: {
    width: '100%',
    height: 200,
    resizeMode: 'cover',
  },
  formSection: {
    marginBottom: 24,
  },
  input: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    marginBottom: 16,
  },
  textArea: {
    height: 80,
    textAlignVertical: 'top',
  },
  pickerContainer: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 8,
    marginBottom: 16,
  },
  submitButton: {
    backgroundColor: '#2563eb',
    borderRadius: 8,
    padding: 16,
    alignItems: 'center',
  },
  buttonDisabled: {
    backgroundColor: '#94a3b8',
  },
  submitButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  secondaryButton: {
    marginTop: 12,
    borderWidth: 1,
    borderColor: '#cbd5f5',
    borderRadius: 12,
    padding: 14,
    alignItems: 'center',
    backgroundColor: '#fff',
  },
  secondaryButtonText: {
    color: '#1e3a8a',
    fontSize: 15,
    fontWeight: '600',
  },
});
