import { createSlice } from '@reduxjs/toolkit';
import AsyncStorage from '@react-native-async-storage/async-storage';

const initialState = {
  isAuthenticated: false,
  user: null,
  accessToken: null,
  role: null,
};

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setCredentials: (state, action) => {
      state.isAuthenticated = true;
      state.user = action.payload.user;
      state.accessToken = action.payload.access;
      state.role = action.payload.user.role;
      AsyncStorage.setItem('accessToken', action.payload.access);
    },
    logout: (state) => {
      state.isAuthenticated = false;
      state.user = null;
      state.accessToken = null;
      AsyncStorage.removeItem('accessToken');
    },
  },
});
export const { setCredentials, logout } = authSlice.actions;
export default authSlice.reducer;