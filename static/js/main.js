function setButtonLoading(buttonId, isLoading, loadingText = "") {
  const button = document.getElementById(buttonId);
  if (!button) return;

  const textSpan = button.querySelector(".btn-text");

  // Store original text
  if (!button.dataset.originalText) {
    button.dataset.originalText = textSpan.textContent;
  }

  if (isLoading) {
    button.classList.add("loading");
    button.disabled = true;
    if (loadingText) {
      textSpan.textContent = loadingText;
    }
  } else {
    button.classList.remove("loading");
    button.disabled = false;
    textSpan.textContent = button.dataset.originalText;
  }
}

function showForm(formType) {
  const loginForm = document.getElementById("login-form");
  const signupForm = document.getElementById("signup-form");
  const forgotForm = document.getElementById("forgot-form");
  const tabButtons = document.querySelectorAll(".tab-button");

  // Hide all forms
  loginForm.classList.remove("active");
  signupForm.classList.remove("active");
  forgotForm.classList.remove("active");

  // Remove active class from all tabs
  tabButtons.forEach((tab) => tab.classList.remove("active"));

  // Show selected form and activate corresponding tab
  if (formType === "login") {
    loginForm.classList.add("active");
    tabButtons[0].classList.add("active");
  } else if (formType === "signup") {
    signupForm.classList.add("active");
    tabButtons[1].classList.add("active");
  }
}

function handlePasswordReset(event) {
  event.preventDefault();
  setButtonLoading("pass-btn", true, "Resetting...");
  
  const formData = new FormData(event.target);
  
  fetch(window.location.href, {
      method: "POST",
      body: formData,
      headers: {
          "X-CSRFToken": formData.get("csrfmiddlewaretoken"),
          "X-Requested-With": "XMLHttpRequest"
      },
  })
  .then(response => response.json())
  .then(data => {
      if (data.success) {
          // Success: Show success message for 2 seconds, then redirect
          showMessage(data.message, 'success');
          setTimeout(() => {
              window.location.href = data.redirect_url;
          }, 2000);
      } else {
          // Error: Show error message immediately without reload
          setButtonLoading("pass-btn", false);
          if (data.message) {
              showMessage(data.message, 'error');
          } else {
              window.location.reload(); // Fallback to reload for Django messages
          }
      }
  })
  .catch(error => {
      console.error("Password Reset Error:", error);
      setButtonLoading("pass-btn", false);
      alert("An error occurred. Please try again.");
  });
}


function showMessage(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type === 'success' ? 'success' : 'error'}`;
    alertDiv.textContent = message;
    
    // Insert at the top of form-container
    const formContainer = document.querySelector('.form-container');
    formContainer.insertBefore(alertDiv, formContainer.firstChild);
}
// Show forgot password form
function showForgotPassword() {
  document.getElementById("login-form").classList.remove("active");
  document.getElementById("forgot-form").classList.add("active");
  document
    .querySelectorAll(".tab-button")
    .forEach((tab) => tab.classList.remove("active"));
}

// Popup functions
function showPopup(type, title, message, duration = 2000) {
  const overlay = document.getElementById("popup-overlay");
  const popup = document.getElementById("popup");
  const icon = document.getElementById("popup-icon");
  const titleEl = document.getElementById("popup-title");
  const messageEl = document.getElementById("popup-message");

  // Set content
  titleEl.textContent = title;
  messageEl.textContent = message;

  // Set type (success or error)
  popup.className = "popup";
  if (type === "success") {
    popup.classList.add("popup-success");
    icon.textContent = "✓";
  } else {
    popup.classList.add("popup-error");
    icon.textContent = "✕";
  }

  // Show popup
  overlay.style.display = "flex";

  // Auto hide after duration
  if (duration > 0) {
    setTimeout(() => {
      hidePopup();
    }, duration);
  }
}

function hidePopup() {
  document.getElementById("popup-overlay").style.display = "none";
}

// Handle login form submission
function handleLogin(event) {
  event.preventDefault();
  setButtonLoading("login-btn", true, "Signing in...");

  const formData = new FormData(event.target);
  const email = formData.get("email");
  const password = formData.get("password");

  // Basic validation
  if (!email || !password) {
    setButtonLoading("login-btn", false); // Reset button state
    showPopup("error", "Error", "Please fill in all fields");
    return;
  }

  // Submit form via AJAX or fetch
  fetch(event.target.action, {
    method: "POST",
    body: formData,
    headers: {
      "X-CSRFToken": formData.get("csrfmiddlewaretoken"),
      "X-Requested-With": "XMLHttpRequest",
    },
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.success) {
        // ✅ Success flow
        setTimeout(() => {
          setButtonLoading("login-btn", false);
          showPopup("success", "Success", "Login successful! Redirecting...", 2000);
          setTimeout(() => {
            window.location.href = data.redirect || "/";
          }, 2000);
        }, 2000);
      } else {
        // ❌ Error flow with delay
        setTimeout(() => {
          setButtonLoading("login-btn", false);
          showPopup("error", "Login Failed", data.message || "Invalid email or password");
        }, 3000);
      }
    })
    .catch((error) => {
      console.error("Login error:", error);
      // ❌ Network error delay
      setTimeout(() => {
        setButtonLoading("login-btn", false);
        showPopup("error", "Error", "An error occurred. Please try again.");
      }, 3000);
    });
  }

// Handle signup form submission
function handleSignup(event) {
  event.preventDefault();
  setButtonLoading("signup-btn", true, "Registering...");

  const formData = new FormData(event.target);
  const password1 = formData.get("password1");
  const password2 = formData.get("password2");

  // Password confirmation check
  if (password1 !== password2) {
    showPopup("error", "Error", "Passwords do not match");
    setButtonLoading("signup-btn", false); // Reset button state
    return;
  }

  // Submit form via AJAX or fetch
  fetch(event.target.action, {
    method: "POST",
    body: formData,
    headers: {
      "X-CSRFToken": formData.get("csrfmiddlewaretoken"),
      "X-Requested-With": "XMLHttpRequest",
    },
  })
    .then((response) => response.json())
    .then((data) => {
      setButtonLoading("signup-btn", false);
      if (data.success) {
        showPopup(
          "success",
          "Account Created",
          "Your account has been created successfully!",
          2000
        );
        setTimeout(() => {
          window.location.href = data.redirect || "/";
        }, 2000);
      } else {
        let errorMessage = "Registration failed";
        if (data.errors) {
          if (data.errors.username && data.errors.email) {
            errorMessage = "Username and email already exist";
          } else if (data.errors.username) {
            errorMessage = "Username already exists";
          } else if (data.errors.email) {
            errorMessage = "Email already exists";
          } else {
            errorMessage = Object.values(data.errors).flat().join(", ");
          }
        }
        showPopup("error", "Registration Failed", errorMessage);
      }
    })
    .catch((error) => {
      console.error("Signup error:", error);
      setTimeout(() => {
        setButtonLoading("signup-btn", false);
        showPopup("error", "Error", "An error occurred. Please try again.");
      }, 3000);
    });
}
// Handle forgot password form submission
function handleForgotPassword(event) {
    event.preventDefault();
    setButtonLoading("reset-btn", true, "Sending...");
  
    const formData = new FormData(event.target);
  
    fetch(event.target.action, {
      method: "POST",
      body: formData,
      headers: {
        "X-CSRFToken": formData.get("csrfmiddlewaretoken"),
        "X-Requested-With": "XMLHttpRequest"  // 👈 important
      },
    })
    .then((response) => response.json())
    .then((data) => {
        // thoda delay de 1.5s tak spinner visible rahe
        setTimeout(() => {
          setButtonLoading("reset-btn", false);
      
          if (data.success) {
            showPopup("success", "Email Sent", data.message, 3000);
            setTimeout(() => {
              showForm("login");
              document.getElementById("forgot-form").reset();
            }, 3000);
          } else {
            showPopup("error", "Error", data.message || "Email not found");
          }
        }, 1500);
      })
      .catch((error) => {
        console.error("Forgot Password Error:", error);
        setTimeout(() => {
          setButtonLoading("reset-btn", false);
          showPopup("error", "Error", "An error occurred. Please try again.");
        }, 1500);
      });      
    }
// Close popup when clicking outside
document
  .getElementById("popup-overlay")
  .addEventListener("click", function (event) {
    if (event.target === this) {
      hidePopup();
    }
  });

function checkPasswordStrength(password) {
  const strengthElement = document.getElementById("password-strength");
  const strengthBar = document.getElementById("strength-bar");

  // If password is empty, hide the strength indicator
  if (!password) {
    strengthElement.style.display = "none";
    return;
  }

  // Show the strength indicator
  strengthElement.style.display = "block";

  let score = 0;
  let feedback = [];

  // Check password length
  if (password.length >= 8) {
    score += 1;
  } else {
    feedback.push("At least 8 characters");
  }

  if (password.length >= 12) {
    score += 1;
  }

  // Check for lowercase letters
  if (/[a-z]/.test(password)) {
    score += 1;
  } else {
    feedback.push("Include lowercase letters");
  }

  // Check for uppercase letters
  if (/[A-Z]/.test(password)) {
    score += 1;
  } else {
    feedback.push("Include uppercase letters");
  }

  // Check for numbers
  if (/\d/.test(password)) {
    score += 1;
  } else {
    feedback.push("Include numbers");
  }

  // Check for special characters
  if (/[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password)) {
    score += 1;
  } else {
    feedback.push("Include special characters");
  }

  // Check for common patterns (consecutive characters, repeated characters)
  if (
    !/(.)\1{2,}/.test(password) &&
    !/123|abc|qwe|password|admin/i.test(password)
  ) {
    score += 1;
  }

  // Determine strength level and styling
  let strengthText = "";
  let strengthClass = "";
  let barWidth = "0%";

  if (score <= 2) {
    strengthText = "Weak";
    strengthClass = "weak";
    barWidth = "25%";
  } else if (score <= 4) {
    strengthText = "Fair";
    strengthClass = "fair";
    barWidth = "50%";
  } else if (score <= 5) {
    strengthText = "Good";
    strengthClass = "good";
    barWidth = "75%";
  } else {
    strengthText = "Strong";
    strengthClass = "strong";
    barWidth = "100%";
  }

  // Update the strength bar
  strengthBar.style.width = barWidth;
  strengthBar.className = `strength-bar ${strengthClass}`;

  // Create or update strength text
  let strengthTextElement = document.getElementById("strength-text");
  if (!strengthTextElement) {
    strengthTextElement = document.createElement("div");
    strengthTextElement.id = "strength-text";
    strengthTextElement.className = "strength-text";
    strengthElement.appendChild(strengthTextElement);
  }

  strengthTextElement.textContent = `Password Strength: ${strengthText}`;
  strengthTextElement.className = `strength-text ${strengthClass}`;

  // Show feedback for improvement (optional)
  let feedbackElement = document.getElementById("password-feedback");
  if (feedback.length > 0) {
    if (!feedbackElement) {
      feedbackElement = document.createElement("div");
      feedbackElement.id = "password-feedback";
      feedbackElement.className = "password-feedback";
      strengthElement.appendChild(feedbackElement);
    }
    feedbackElement.textContent = `Suggestions: ${feedback.join(", ")}`;
    feedbackElement.style.display = "block";
  } else if (feedbackElement) {
    feedbackElement.style.display = "none";
  }
}

function calculatePasswordStrength(password) {
  let score = 0;
  if (password.length >= 8) score += 25;
  if (/[a-z]/.test(password)) score += 25;
  if (/[A-Z]/.test(password)) score += 25;
  if (/[0-9]/.test(password)) score += 25;

  let color = "#f44336"; // red
  if (score >= 75) color = "#4CAF50"; // green
  else if (score >= 50) color = "#ff9800"; // orange
  else if (score >= 25) color = "#ffeb3b"; // yellow

  return { percentage: score, color: color };
}

function togglePassword(fieldId, toggleBtn) {
  const input = document.getElementById(fieldId);
  const icon = toggleBtn.querySelector("i");

  // Toggle password visibility
  input.type = input.type === "password" ? "text" : "password";

  // Toggle eye / eye-slash icon
  icon.classList.toggle("fa-eye");
  icon.classList.toggle("fa-eye-slash");

  // Trigger animation
  toggleBtn.classList.toggle("active");
}

