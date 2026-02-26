import { test, expect } from '@playwright/test';

const BASE_URL = process.env.PLAYWRIGHT_BASE_URL || 'http://localhost:5175';
const REGISTRATION_URL = `${BASE_URL}/exercise6`;

test.beforeEach(async ({ page }) => {
  await page.goto(REGISTRATION_URL, { waitUntil: 'load', timeout: 30000 });
  await expect(page).toHaveURL(/exercise6/);
  await page.waitForSelector('#root > *', { timeout: 20000 });
  await expect(
    page.getByRole('heading', { name: /Create Account/i })
  ).toBeVisible({ timeout: 10000 });
});

test.describe('Registration Form - Field validation', () => {
  test('shows validation errors when step 1 fields are empty', async ({
    page,
  }) => {
    await expect(page.getByTestId('step-1')).toBeVisible();
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('form-errors')).toBeVisible();
    await expect(page.getByTestId('error-firstName')).toContainText(
      'First name is required'
    );
    await expect(page.getByTestId('error-lastName')).toContainText(
      'Last name is required'
    );
    await expect(page.getByTestId('error-email')).toContainText(
      'Email is required'
    );
  });

  test('shows error for invalid email format', async ({ page }) => {
    await page.getByLabel('First Name').fill('John');
    await page.getByLabel('Last Name').fill('Doe');
    await page.getByLabel('Email').fill('invalid-email');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('error-email')).toContainText(
      'valid email address'
    );
  });

  test('shows validation errors when step 2 fields are invalid', async ({
    page,
  }) => {
    await page.getByLabel('First Name').fill('John');
    await page.getByLabel('Last Name').fill('Doe');
    await page.getByLabel('Email').fill('john@example.com');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('step-2')).toBeVisible();
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('form-errors')).toBeVisible();
    await expect(page.getByTestId('error-username')).toBeVisible();
    await expect(page.getByTestId('error-password')).toBeVisible();
  });

  test('shows error for short password', async ({ page }) => {
    await page.getByLabel('First Name').fill('John');
    await page.getByLabel('Last Name').fill('Doe');
    await page.getByLabel('Email').fill('john@example.com');
    await page.getByTestId('button-next').click();

    await page.getByLabel('Username').fill('johndoe');
    await page.getByLabel('Password').fill('short');
    await page.getByLabel('Confirm Password').fill('short');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('error-password')).toContainText(
      'at least 8 characters'
    );
  });

  test('shows error when passwords do not match', async ({ page }) => {
    await page.getByLabel('First Name').fill('John');
    await page.getByLabel('Last Name').fill('Doe');
    await page.getByLabel('Email').fill('john@example.com');
    await page.getByTestId('button-next').click();

    await page.getByLabel('Username').fill('johndoe');
    await page.getByLabel('Password').fill('SecurePass123');
    await page.getByLabel('Confirm Password').fill('DifferentPass123');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('error-confirmPassword')).toContainText(
      'Passwords do not match'
    );
  });

  test('shows error for invalid username format', async ({ page }) => {
    await page.getByLabel('First Name').fill('John');
    await page.getByLabel('Last Name').fill('Doe');
    await page.getByLabel('Email').fill('john@example.com');
    await page.getByTestId('button-next').click();

    await page.getByLabel('Username').fill('ab');
    await page.getByLabel('Password').fill('SecurePass123');
    await page.getByLabel('Confirm Password').fill('SecurePass123');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('error-username')).toContainText(
      '3–20 characters'
    );
  });

  test('shows error when terms not accepted on step 3', async ({ page }) => {
    await page.getByLabel('First Name').fill('John');
    await page.getByLabel('Last Name').fill('Doe');
    await page.getByLabel('Email').fill('john@example.com');
    await page.getByTestId('button-next').click();

    await page.getByLabel('Username').fill('johndoe');
    await page.getByLabel('Password').fill('SecurePass123');
    await page.getByLabel('Confirm Password').fill('SecurePass123');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('step-3')).toBeVisible();
    await page.getByTestId('button-submit').click();

    await expect(page.getByTestId('error-acceptTerms')).toContainText(
      'accept the terms'
    );
  });
});

test.describe('Registration Form - Navigation between steps', () => {
  test('advances from step 1 to step 2 with valid data', async ({ page }) => {
    await expect(page.getByTestId('step-1')).toBeVisible();
    await page.getByLabel('First Name').fill('Jane');
    await page.getByLabel('Last Name').fill('Smith');
    await page.getByLabel('Email').fill('jane@example.com');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('step-2')).toBeVisible();
    await expect(page.getByTestId('step-1')).not.toBeVisible();
  });

  test('advances from step 2 to step 3 with valid data', async ({ page }) => {
    await page.getByLabel('First Name').fill('Jane');
    await page.getByLabel('Last Name').fill('Smith');
    await page.getByLabel('Email').fill('jane@example.com');
    await page.getByTestId('button-next').click();

    await page.getByLabel('Username').fill('janesmith');
    await page.getByLabel('Password').fill('SecurePass123');
    await page.getByLabel('Confirm Password').fill('SecurePass123');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('step-3')).toBeVisible();
    await expect(page.getByTestId('step-2')).not.toBeVisible();
  });

  test('back button returns to previous step', async ({ page }) => {
    await page.getByLabel('First Name').fill('Jane');
    await page.getByLabel('Last Name').fill('Smith');
    await page.getByLabel('Email').fill('jane@example.com');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('step-2')).toBeVisible();
    await page.getByTestId('button-back').click();

    await expect(page.getByTestId('step-1')).toBeVisible();
    await expect(page.getByLabel('First Name')).toHaveValue('Jane');
  });

  test('back button clears errors when returning', async ({ page }) => {
    await page.getByTestId('button-next').click();
    await expect(page.getByTestId('form-errors')).toBeVisible();

    await page.getByLabel('First Name').fill('Jane');
    await page.getByLabel('Last Name').fill('Smith');
    await page.getByLabel('Email').fill('jane@example.com');
    await page.getByTestId('button-next').click();

    await page.getByTestId('button-back').click();
    await expect(page.getByTestId('form-errors')).not.toBeVisible();
  });

  test('step indicator reflects current step', async ({ page }) => {
    const indicator = page.getByTestId('step-indicator');
    await expect(indicator).toBeVisible();

    await page.getByLabel('First Name').fill('Jane');
    await page.getByLabel('Last Name').fill('Smith');
    await page.getByLabel('Email').fill('jane@example.com');
    await page.getByTestId('button-next').click();

    await expect(page.locator('[aria-current="step"]')).toBeVisible();
  });
});

test.describe('Registration Form - Form submission and success state', () => {
  test('submits successfully with all valid data', async ({ page }) => {
    await page.getByLabel('First Name').fill('Alice');
    await page.getByLabel('Last Name').fill('Johnson');
    await page.getByLabel('Email').fill('alice@example.com');
    await page.getByTestId('button-next').click();

    await page.getByLabel('Username').fill('alicej');
    await page.getByLabel('Password').fill('SecurePass123');
    await page.getByLabel('Confirm Password').fill('SecurePass123');
    await page.getByTestId('button-next').click();

    await page.getByTestId('input-acceptTerms').check();
    await page.getByTestId('button-submit').click();

    await expect(page.getByTestId('registration-success')).toBeVisible();
    await expect(page.getByRole('heading', { name: /Registration Complete/i })).toBeVisible();
    await expect(page.getByText(/Thank you, Alice/)).toBeVisible();
  });

  test('success state shows confirmation message', async ({ page }) => {
    await page.getByLabel('First Name').fill('Bob');
    await page.getByLabel('Last Name').fill('Williams');
    await page.getByLabel('Email').fill('bob@example.com');
    await page.getByTestId('button-next').click();

    await page.getByLabel('Username').fill('bobw');
    await page.getByLabel('Password').fill('MyPassword99');
    await page.getByLabel('Confirm Password').fill('MyPassword99');
    await page.getByTestId('button-next').click();

    await page.getByTestId('input-acceptTerms').check();
    await page.getByTestId('button-submit').click();

    await expect(page.getByTestId('registration-success')).toHaveAttribute(
      'role',
      'status'
    );
    await expect(page.getByTestId('registration-success')).toHaveAttribute(
      'aria-live',
      'polite'
    );
  });
});

test.describe('Registration Form - Error messages', () => {
  test('error summary displays when validation fails', async ({ page }) => {
    await page.getByTestId('button-next').click();

    const formErrors = page.getByTestId('form-errors');
    await expect(formErrors).toBeVisible();
    await expect(formErrors).toContainText('Please fix the following errors');
  });

  test('field-level errors clear when user corrects input', async ({
    page,
  }) => {
    await page.getByLabel('Email').fill('bad');
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('error-email')).toBeVisible();

    await page.getByLabel('Email').fill('good@example.com');
    await expect(page.getByTestId('error-email')).not.toBeVisible();
  });
});

test.describe('Registration Form - Accessibility', () => {
  test('all form inputs have associated labels', async ({ page }) => {
    await expect(page.getByLabel('First Name')).toBeVisible();
    await expect(page.getByLabel('Last Name')).toBeVisible();
    await expect(page.getByLabel('Email')).toBeVisible();

    await page.getByLabel('First Name').fill('Test');
    await page.getByLabel('Last Name').fill('User');
    await page.getByLabel('Email').fill('test@example.com');
    await page.getByTestId('button-next').click();

    await expect(page.getByLabel('Username')).toBeVisible();
    await expect(page.getByLabel('Password')).toBeVisible();
    await expect(page.getByLabel('Confirm Password')).toBeVisible();

    await page.getByLabel('Username').fill('testuser');
    await page.getByLabel('Password').fill('SecurePass123');
    await page.getByLabel('Confirm Password').fill('SecurePass123');
    await page.getByTestId('button-next').click();

    await expect(
      page.getByLabel('I accept the terms and conditions')
    ).toBeVisible();
  });

  test('error messages have role="alert" for screen reader announcements', async ({
    page,
  }) => {
    await page.getByTestId('button-next').click();

    const alerts = page.getByRole('alert');
    await expect(alerts.first()).toBeVisible();
    const count = await alerts.count();
    expect(count).toBeGreaterThan(0);
  });

  test('form error summary has role="alert" and aria-live', async ({
    page,
  }) => {
    await page.getByTestId('button-next').click();

    const formErrors = page.getByTestId('form-errors');
    await expect(formErrors).toHaveAttribute('role', 'alert');
    await expect(formErrors).toHaveAttribute('aria-live', 'assertive');
  });

  test('individual field errors have role="alert"', async ({ page }) => {
    await page.getByTestId('button-next').click();

    const firstNameError = page.getByTestId('error-firstName');
    await expect(firstNameError).toBeVisible();
    await expect(firstNameError).toHaveAttribute('role', 'alert');
  });

  test('inputs have aria-invalid when validation fails', async ({ page }) => {
    await page.getByTestId('button-next').click();

    await expect(page.getByTestId('input-firstName')).toHaveAttribute(
      'aria-invalid',
      'true'
    );
  });

  test('step indicator has aria-current for current step', async ({
    page,
  }) => {
    const currentStep = page.locator('[aria-current="step"]');
    await expect(currentStep).toBeVisible();
  });
});
