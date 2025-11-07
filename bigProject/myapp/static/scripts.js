// Form data storage
const formData = {
  personalInfo: {},
  baccalaureate: {},
  specialization: '',
  documents: {}
};

// DOM Elements
const steps = document.querySelectorAll('.form-step');
const progressText = document.getElementById('progress-text');
const stepIndicators = [
  document.getElementById('step-indicator-1'),
  document.getElementById('step-indicator-2'),
  document.getElementById('step-indicator-3'),
  document.getElementById('step-indicator-4')
];

let currentStep = 0;

// Initialize form
document.addEventListener('DOMContentLoaded', function() {
  initializeForm();
  setupEventListeners();
  loadSavedData();
});

function initializeForm() {
  goToStep(0);
  setupFileUploads();
  setupSpecializationCards();
}

function setupEventListeners() {
  // Navigation buttons
  document.getElementById('next-1').addEventListener('click', () => nextStep(0));
  document.getElementById('next-2').addEventListener('click', () => nextStep(1));
  document.getElementById('next-3').addEventListener('click', () => nextStep(2));
  
  document.getElementById('prev-2').addEventListener('click', () => goToStep(0));
  document.getElementById('prev-3').addEventListener('click', () => goToStep(1));
  document.getElementById('prev-4').addEventListener('click', () => goToStep(2));
  
  document.getElementById('submit-btn').addEventListener('click', handleSubmit);
  document.getElementById('new-application').addEventListener('click', () => location.reload());

  // Real-time validation
  setupRealTimeValidation();
}

function setupRealTimeValidation() {
  const inputs = document.querySelectorAll('input, select');
  inputs.forEach(input => {
    input.addEventListener('blur', () => validateField(input));
    input.addEventListener('input', () => clearError(input));
  });
}

function setupFileUploads() {
  const fileInputs = document.querySelectorAll('input[type="file"]');
  
  fileInputs.forEach(input => {
    const fileUpload = input.closest('.file-upload');
    const fileName = document.getElementById(input.id + '-name');
    
    // Click to upload
    fileUpload.addEventListener('click', () => input.click());
    
    // File selection
    input.addEventListener('change', (e) => handleFileSelect(e, fileName));
    
    // Drag and drop
    fileUpload.addEventListener('dragover', (e) => {
      e.preventDefault();
      fileUpload.classList.add('dragover');
    });
    
    fileUpload.addEventListener('dragleave', () => {
      fileUpload.classList.remove('dragover');
    });
    
    fileUpload.addEventListener('drop', (e) => {
      e.preventDefault();
      fileUpload.classList.remove('dragover');
      
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        input.files = files;
        handleFileSelect({ target: input }, fileName);
      }
    });
  });
}

function handleFileSelect(event, fileNameElement) {
  const file = event.target.files[0];
  const input = event.target;
  
  if (file) {
    // Validate file size (5MB for documents, 2MB for photos)
    const maxSize = input.id === 'personal-photo' ? 2 * 1024 * 1024 : 5 * 1024 * 1024;
    
    if (file.size > maxSize) {
      showError(input, `حجم الملف كبير جداً. الحد الأقصى ${maxSize / (1024 * 1024)}MB`);
      input.value = '';
      return;
    }
    
    // Validate file type
    const allowedTypes = input.accept.split(',').map(type => type.trim());
    const fileType = '.' + file.name.split('.').pop().toLowerCase();
    const mimeType = file.type;
    
    if (!allowedTypes.some(type => type === fileType || type === mimeType || 
        (type.startsWith('image/') && mimeType.startsWith('image/')))) {
      showError(input, 'نوع الملف غير مدعوم');
      input.value = '';
      return;
    }
    
    fileNameElement.textContent = `✓ ${file.name}`;
    fileNameElement.classList.add('show');
    clearError(input);
  } else {
    fileNameElement.textContent = '';
    fileNameElement.classList.remove('show');
  }
}

function setupSpecializationCards() {
  const cards = document.querySelectorAll('.specialization-card');
  
  cards.forEach(card => {
    const radio = card.querySelector('input[type="radio"]');
    
    card.addEventListener('click', () => {
      // Remove selected class from all cards
      cards.forEach(c => c.classList.remove('selected'));
      
      // Add selected class to clicked card
      card.classList.add('selected');
      
      // Check the radio button
      radio.checked = true;
      
      // Clear any previous error
      clearSpecializationError();
    });
    
    // Handle keyboard navigation
    card.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        card.click();
      }
    });
  });
}

function nextStep(stepIndex) {
  if (validateStep(stepIndex)) {
    saveFormData(stepIndex);
    goToStep(stepIndex + 1);
  }
}

function goToStep(stepIndex) {
  currentStep = stepIndex;
  
  // Hide all steps
  steps.forEach((step, i) => {
    step.classList.remove('active');
    setTimeout(() => {
      if (i !== stepIndex) step.style.display = 'none';
    }, 300);
  });
  
  // Show target step
  setTimeout(() => {
    steps[stepIndex].style.display = 'block';
    setTimeout(() => {
      steps[stepIndex].classList.add('active');
    }, 10);
  }, 300);
  
  // Update progress indicators
  stepIndicators.forEach((indicator, i) => {
    indicator.classList.toggle('active', i <= stepIndex);
  });
  
  // Update progress text
  updateProgressText(stepIndex);
  
  // Scroll to top
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function updateProgressText(stepIndex) {
  const stepNames = [
    "البيانات الشخصية", 
    "بيانات البكالوريا", 
    "التخصص المطلوب", 
    "الوثائق المطلوبة"
  ];
  const percentages = ["25%", "50%", "75%", "100%"];
  
  progressText.style.opacity = '0';
  progressText.style.transform = 'translateY(-5px)';
  
  setTimeout(() => {
    progressText.textContent = `${stepNames[stepIndex]} ${stepIndex + 1} من 4 (${percentages[stepIndex]})`;
    progressText.style.opacity = '1';
    progressText.style.transform = 'translateY(0)';
  }, 150);
}

function validateStep(stepIndex) {
  let isValid = true;
  const currentStepElement = steps[stepIndex];
  
  // Clear previous errors
  clearAllErrors(currentStepElement);
  
  switch(stepIndex) {
    case 0:
      isValid = validatePersonalInfo();
      break;
    case 1:
      isValid = validateBaccalaureate();
      break;
    case 2:
      isValid = validateSpecialization();
      break;
    case 3:
      isValid = validateDocuments();
      break;
  }
  
  return isValid;
}

function validatePersonalInfo() {
  let isValid = true;
  
  // Full name validation
  const fullName = document.getElementById('full-name');
  if (!fullName.value.trim()) {
    showError(fullName, 'الاسم الكامل مطلوب');
    isValid = false;
  } else if (fullName.value.trim().length < 3) {
    showError(fullName, 'الاسم يجب أن يكون 3 أحرف على الأقل');
    isValid = false;
  }
  
  // Birth date validation
  const birthDate = document.getElementById('birth-date');
  if (!birthDate.value) {
    showError(birthDate, 'تاريخ الميلاد مطلوب');
    isValid = false;
  } else {
    const age = calculateAge(new Date(birthDate.value));
    if (age < 16 || age > 35) {
      showError(birthDate, 'العمر يجب أن يكون بين 16 و 35 سنة');
      isValid = false;
    }
  }
  
  // National ID validation
  const nationalId = document.getElementById('national-id');
  if (!nationalId.value.trim()) {
    showError(nationalId, 'رقم البطاقة الوطنية مطلوب');
    isValid = false;
  } else if (!/^[A-Z]{1,2}\d{4,8}$/.test(nationalId.value.trim())) {
    showError(nationalId, 'تنسيق رقم البطاقة الوطنية غير صحيح');
    isValid = false;
  }
  
  // Phone validation
  const phone = document.getElementById('phone');
  if (!phone.value.trim()) {
    showError(phone, 'رقم الهاتف مطلوب');
    isValid = false;
  } else if (!/^0[5-7]\d{8}$/.test(phone.value.replace(/\s/g, ''))) {
    showError(phone, 'تنسيق رقم الهاتف غير صحيح');
    isValid = false;
  }
  
  // Email validation
  const email = document.getElementById('email');
  if (!email.value.trim()) {
    showError(email, 'البريد الإلكتروني مطلوب');
    isValid = false;
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    showError(email, 'تنسيق البريد الإلكتروني غير صحيح');
    isValid = false;
  }
  
  return isValid;
}

function validateBaccalaureate() {
  let isValid = true;
  
  const fields = ['bac-year', 'bac-type', 'bac-number', 'bac-grade'];
  
  fields.forEach(fieldId => {
    const field = document.getElementById(fieldId);
    if (!field.value.trim()) {
      showError(field, 'هذا الحقل مطلوب');
      isValid = false;
    }
  });
  
  // Grade validation
  const grade = document.getElementById('bac-grade');
  if (grade.value) {
    const gradeValue = parseFloat(grade.value);
    if (gradeValue < 10 || gradeValue > 20) {
      showError(grade, 'المعدل يجب أن يكون بين 10 و 20');
      isValid = false;
    }
  }
  
  return isValid;
}

function validateSpecialization() {
  const selectedSpec = document.querySelector('input[name="specialization"]:checked');
  if (!selectedSpec) {
    showSpecializationError('يرجى اختيار تخصص واحد');
    return false;
  }
  return true;
}

function validateDocuments() {
  let isValid = true;
  
  const requiredFiles = ['bac-certificate', 'bac-grades', 'national-id-copy', 'personal-photo'];
  
  requiredFiles.forEach(fileId => {
    const fileInput = document.getElementById(fileId);
    if (!fileInput.files || fileInput.files.length === 0) {
      showError(fileInput, 'هذا الملف مطلوب');
      isValid = false;
    }
  });
  
  return isValid;
}

function validateField(field) {
  clearError(field);
  
  if (field.hasAttribute('required') && !field.value.trim()) {
    showError(field, 'هذا الحقل مطلوب');
    return false;
  }
  
  // Specific validations
  switch(field.type) {
    case 'email':
      if (field.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(field.value)) {
        showError(field, 'تنسيق البريد الإلكتروني غير صحيح');
        return false;
      }
      break;
    case 'tel':
      if (field.value && !/^0[5-7]\d{8}$/.test(field.value.replace(/\s/g, ''))) {
        showError(field, 'تنسيق رقم الهاتف غير صحيح');
        return false;
      }
      break;
    case 'number':
      if (field.id === 'bac-grade' && field.value) {
        const grade = parseFloat(field.value);
        if (grade < 10 || grade > 20) {
          showError(field, 'المعدل يجب أن يكون بين 10 و 20');
          return false;
        }
      }
      break;
  }
  
  return true;
}

function showError(field, message) {
  const errorElement = document.getElementById(field.id + '-error');
  if (errorElement) {
    errorElement.textContent = message;
    errorElement.classList.add('show');
  }
  field.style.borderColor = 'var(--error)';
}

function clearError(field) {
  const errorElement = document.getElementById(field.id + '-error');
  if (errorElement) {
    errorElement.classList.remove('show');
  }
  field.style.borderColor = '';
}

function clearAllErrors(container) {
  const errorElements = container.querySelectorAll('.error-message');
  errorElements.forEach(error => error.classList.remove('show'));
  
  const fields = container.querySelectorAll('input, select');
  fields.forEach(field => field.style.borderColor = '');
}

function showSpecializationError(message) {
  // Create or update specialization error message
  let errorElement = document.getElementById('specialization-error');
  if (!errorElement) {
    errorElement = document.createElement('div');
    errorElement.id = 'specialization-error';
    errorElement.className = 'error-message';
    document.querySelector('.specialization-grid').after(errorElement);
  }
  errorElement.textContent = message;
  errorElement.classList.add('show');
}

function clearSpecializationError() {
  const errorElement = document.getElementById('specialization-error');
  if (errorElement) {
    errorElement.classList.remove('show');
  }
}

function saveFormData(stepIndex) {
  switch(stepIndex) {
    case 0:
      formData.personalInfo = {
        fullName: document.getElementById('full-name').value,
        birthDate: document.getElementById('birth-date').value,
        nationalId: document.getElementById('national-id').value,
        phone: document.getElementById('phone').value,
        email: document.getElementById('email').value
      };
      break;
    case 1:
      formData.baccalaureate = {
        bacYear: document.getElementById('bac-year').value,
        bacType: document.getElementById('bac-type').value,
        bacNumber: document.getElementById('bac-number').value,
        bacGrade: document.getElementById('bac-grade').value
      };
      break;
    case 2:
      const selectedSpec = document.querySelector('input[name="specialization"]:checked');
      formData.specialization = selectedSpec ? selectedSpec.value : '';
      break;
    case 3:
      // Files are already handled in the file upload events
      break;
  }
  
  // Save to localStorage
  localStorage.setItem('universityApplication', JSON.stringify(formData));
}

function loadSavedData() {
  const saved = localStorage.getItem('universityApplication');
  if (saved) {
    const data = JSON.parse(saved);
    
    // Load personal info
    if (data.personalInfo) {
      Object.keys(data.personalInfo).forEach(key => {
        const field = document.getElementById(key.replace(/([A-Z])/g, '-$1').toLowerCase());
        if (field) field.value = data.personalInfo[key];
      });
    }
    
    // Load baccalaureate info
    if (data.baccalaureate) {
      Object.keys(data.baccalaureate).forEach(key => {
        const field = document.getElementById(key.replace(/([A-Z])/g, '-$1').toLowerCase());
        if (field) field.value = data.baccalaureate[key];
      });
    }
    
    // Load specialization
    if (data.specialization) {
      const radio = document.querySelector(`input[name="specialization"][value="${data.specialization}"]`);
      if (radio) {
        radio.checked = true;
        radio.closest('.specialization-card').classList.add('selected');
      }
    }
  }
}

function handleSubmit(e) {
  e.preventDefault();
  
  if (validateStep(3)) {
    const submitBtn = document.getElementById('submit-btn');
    submitBtn.classList.add('loading');
    submitBtn.textContent = 'جاري الإرسال...';
    
    // Simulate form submission
    setTimeout(() => {
      saveFormData(3);
      showSuccessMessage();
      
      // Clear saved data
      localStorage.removeItem('universityApplication');
    }, 2000);
  }
}

function showSuccessMessage() {
  document.getElementById('step-4').style.display = 'none';
  document.getElementById('success-message').style.display = 'block';
  
  // Update progress to 100%
  stepIndicators.forEach(indicator => indicator.classList.add('active'));
  updateProgressText(3);
}

function calculateAge(birthDate) {
  const today = new Date();
  const birth = new Date(birthDate);
  let age = today.getFullYear() - birth.getFullYear();
  const monthDiff = today.getMonth() - birth.getMonth();
  
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
    age--;
  }
  
  return age;
}

// Utility functions for better UX
function formatPhoneNumber(input) {
  let value = input.value.replace(/\D/g, '');
  if (value.length > 0) {
    value = value.replace(/(\d{4})(\d{2})(\d{2})(\d{2})/, '$1 $2 $3 $4');
  }
  input.value = value;
}

// Add phone formatting
document.getElementById('phone').addEventListener('input', function() {
  formatPhoneNumber(this);
});

// Prevent form submission on Enter key (except in textareas)
document.addEventListener('keydown', function(e) {
  if (e.key === 'Enter' && e.target.tagName !== 'TEXTAREA' && e.target.type !== 'submit') {
    e.preventDefault();
  }document.addEventListener("DOMContentLoaded", () => {
  const steps = document.querySelectorAll(".form-step");
  const indicators = document.querySelectorAll(".progress-step");
  const progressText = document.getElementById("progress-text");
  const form = document.getElementById("application-form");
  const successMessage = document.getElementById("success-message");
  let current = 0;

  function showStep(index) {
    steps.forEach((s, i) => s.classList.toggle("active", i === index));
    indicators.forEach((s, i) => s.classList.toggle("active", i <= index));
    progressText.textContent = `الخطوة ${index + 1} من 4 (${(index + 1) * 25}%)`;
    current = index;
  }

  document.getElementById("next-1").addEventListener("click", () => showStep(1));
  document.getElementById("next-2").addEventListener("click", () => showStep(2));
  document.getElementById("next-3").addEventListener("click", () => showStep(3));
  document.getElementById("prev-2").addEventListener("click", () => showStep(0));
  document.getElementById("prev-3").addEventListener("click", () => showStep(1));
  document.getElementById("prev-4").addEventListener("click", () => showStep(2));

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    form.style.display = "none";
    successMessage.style.display = "block";
  });
});

});

// Auto-save form data periodically
setInterval(() => {
  if (currentStep < 4) {
    saveFormData(currentStep);
  }
}, 30000); // Save every 30 seconds