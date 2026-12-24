-- ============================================================================
-- SchemeSathi - Normalized MySQL 8.0 Database Schema
-- Charset: utf8mb4 (Full support for English, Telugu, and Hindi Unicode)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS schemesathi
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE schemesathi;

-- 1. users
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(180) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. user_profiles
CREATE TABLE IF NOT EXISTS user_profiles (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  full_name VARCHAR(120) NOT NULL,
  date_of_birth DATE NULL,
  age INT NULL,
  gender VARCHAR(30) NULL,
  state VARCHAR(80) NULL,
  district VARCHAR(100) NULL,
  residence_type VARCHAR(20) NULL,
  occupation VARCHAR(80) NULL,
  education_level VARCHAR(80) NULL,
  income_range VARCHAR(50) NULL,
  annual_income INT NULL,
  social_category VARCHAR(40) NULL,
  has_disability BOOLEAN NULL,
  disability_percentage INT NULL,
  is_landowner BOOLEAN NULL,
  is_farmer_laborer BOOLEAN NULL,
  has_white_ration_card BOOLEAN NULL,
  has_pucca_house BOOLEAN NULL,
  has_lpg_connection BOOLEAN NULL,
  is_street_vendor BOOLEAN NULL,
  is_artisan BOOLEAN NULL,
  is_income_tax_payer BOOLEAN NULL,
  has_girl_child_under_10 BOOLEAN NULL,
  is_unmarried BOOLEAN NULL,
  is_widow BOOLEAN NULL,
  is_government_employee BOOLEAN NULL,
  has_mgnregs_card BOOLEAN NULL,
  preferred_language VARCHAR(5) NOT NULL DEFAULT 'en',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_profile_state (state),
  INDEX idx_profile_occupation (occupation),
  CONSTRAINT fk_profile_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. admin_users
CREATE TABLE IF NOT EXISTS admin_users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(80) NOT NULL UNIQUE,
  email VARCHAR(180) NOT NULL UNIQUE,
  full_name VARCHAR(120) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(40) NOT NULL DEFAULT 'ADMIN',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  last_login_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_admin_username (username),
  INDEX idx_admin_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. categories
CREATE TABLE IF NOT EXISTS categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  slug VARCHAR(80) NOT NULL UNIQUE,
  name_en VARCHAR(120) NOT NULL,
  name_te VARCHAR(160) NOT NULL,
  name_hi VARCHAR(160) NOT NULL,
  description_en VARCHAR(300) NULL,
  description_te VARCHAR(350) NULL,
  description_hi VARCHAR(350) NULL,
  icon VARCHAR(60) NOT NULL DEFAULT 'bi-grid',
  color_hex VARCHAR(16) NOT NULL DEFAULT '#0d6efd',
  display_order INT NOT NULL DEFAULT 0,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_categories_slug (slug)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. schemes
CREATE TABLE IF NOT EXISTS schemes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(80) NOT NULL UNIQUE,
  category_id INT NOT NULL,
  scheme_type VARCHAR(20) NOT NULL,
  state VARCHAR(80) NOT NULL DEFAULT 'ALL',
  department VARCHAR(220) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  official_url VARCHAR(500) NOT NULL,
  source_url VARCHAR(500) NULL,
  application_deadline DATE NULL,
  last_verified_date DATE NULL,
  is_featured BOOLEAN NOT NULL DEFAULT FALSE,
  is_verified BOOLEAN NOT NULL DEFAULT TRUE,
  verification_note VARCHAR(300) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_schemes_code (code),
  INDEX idx_schemes_category (category_id),
  INDEX idx_schemes_type (scheme_type),
  INDEX idx_schemes_state (state),
  INDEX idx_schemes_status (status),
  CONSTRAINT fk_scheme_category FOREIGN KEY (category_id)
    REFERENCES categories(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. scheme_translations
CREATE TABLE IF NOT EXISTS scheme_translations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  scheme_id INT NOT NULL,
  language_code VARCHAR(5) NOT NULL,
  name VARCHAR(220) NOT NULL,
  short_description VARCHAR(450) NOT NULL,
  description TEXT NOT NULL,
  benefits TEXT NOT NULL,
  eligibility_summary TEXT NOT NULL,
  application_process TEXT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_scheme_lang (scheme_id, language_code),
  INDEX idx_trans_scheme (scheme_id),
  INDEX idx_trans_lang (language_code),
  CONSTRAINT fk_trans_scheme FOREIGN KEY (scheme_id)
    REFERENCES schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. eligibility_rule_groups
CREATE TABLE IF NOT EXISTS eligibility_rule_groups (
  id INT AUTO_INCREMENT PRIMARY KEY,
  scheme_id INT NOT NULL,
  group_name VARCHAR(140) NOT NULL,
  logic_operator VARCHAR(5) NOT NULL DEFAULT 'AND',
  is_mandatory BOOLEAN NOT NULL DEFAULT TRUE,
  is_exception BOOLEAN NOT NULL DEFAULT FALSE,
  description_en VARCHAR(350) NULL,
  description_te VARCHAR(400) NULL,
  description_hi VARCHAR(400) NULL,
  display_order INT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_rule_group_scheme (scheme_id),
  CONSTRAINT fk_rule_group_scheme FOREIGN KEY (scheme_id)
    REFERENCES schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. eligibility_rules
CREATE TABLE IF NOT EXISTS eligibility_rules (
  id INT AUTO_INCREMENT PRIMARY KEY,
  group_id INT NOT NULL,
  field_name VARCHAR(80) NOT NULL,
  operator VARCHAR(20) NOT NULL,
  expected_value TEXT NULL,
  is_mandatory BOOLEAN NOT NULL DEFAULT TRUE,
  weight INT NOT NULL DEFAULT 10,
  is_sensitive BOOLEAN NOT NULL DEFAULT FALSE,
  missing_prompt_en VARCHAR(255) NULL,
  missing_prompt_te VARCHAR(300) NULL,
  missing_prompt_hi VARCHAR(300) NULL,
  explanation_en VARCHAR(300) NULL,
  explanation_te VARCHAR(350) NULL,
  explanation_hi VARCHAR(350) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_rule_group (group_id),
  INDEX idx_rule_field (field_name),
  CONSTRAINT fk_rule_group FOREIGN KEY (group_id)
    REFERENCES eligibility_rule_groups(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. scheme_documents
CREATE TABLE IF NOT EXISTS scheme_documents (
  id INT AUTO_INCREMENT PRIMARY KEY,
  scheme_id INT NOT NULL,
  doc_code VARCHAR(60) NOT NULL,
  name_en VARCHAR(180) NOT NULL,
  name_te VARCHAR(220) NULL,
  name_hi VARCHAR(220) NULL,
  description_en VARCHAR(350) NULL,
  description_te VARCHAR(400) NULL,
  description_hi VARCHAR(400) NULL,
  is_required BOOLEAN NOT NULL DEFAULT TRUE,
  display_order INT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_doc_scheme (scheme_id),
  CONSTRAINT fk_doc_scheme FOREIGN KEY (scheme_id)
    REFERENCES schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. recommendations
CREATE TABLE IF NOT EXISTS recommendations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  session_token VARCHAR(64) NULL,
  scheme_id INT NOT NULL,
  match_status VARCHAR(25) NOT NULL,
  match_score FLOAT NOT NULL DEFAULT 0,
  mandatory_passed INT NOT NULL DEFAULT 0,
  mandatory_total INT NOT NULL DEFAULT 0,
  optional_passed INT NOT NULL DEFAULT 0,
  optional_total INT NOT NULL DEFAULT 0,
  missing_fields_json TEXT NULL,
  reasons_json TEXT NULL,
  generated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_rec_user (user_id),
  INDEX idx_rec_token (session_token),
  INDEX idx_rec_scheme (scheme_id),
  INDEX idx_rec_status (match_status),
  CONSTRAINT fk_rec_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_rec_scheme FOREIGN KEY (scheme_id)
    REFERENCES schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. saved_schemes
CREATE TABLE IF NOT EXISTS saved_schemes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  scheme_id INT NOT NULL,
  notes VARCHAR(400) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_user_saved_scheme (user_id, scheme_id),
  INDEX idx_saved_user (user_id),
  CONSTRAINT fk_saved_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_saved_scheme FOREIGN KEY (scheme_id)
    REFERENCES schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 12. applications
CREATE TABLE IF NOT EXISTS applications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  scheme_id INT NOT NULL,
  status VARCHAR(40) NOT NULL DEFAULT 'Planning to Apply',
  reference_number VARCHAR(120) NULL,
  submission_date DATE NULL,
  notes TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_user_application_scheme (user_id, scheme_id),
  INDEX idx_app_user (user_id),
  INDEX idx_app_status (status),
  CONSTRAINT fk_app_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_app_scheme FOREIGN KEY (scheme_id)
    REFERENCES schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. user_document_checklists
CREATE TABLE IF NOT EXISTS user_document_checklists (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  scheme_id INT NOT NULL,
  document_id INT NOT NULL,
  is_prepared BOOLEAN NOT NULL DEFAULT FALSE,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_user_document_checklist (user_id, document_id),
  INDEX idx_udc_user (user_id),
  CONSTRAINT fk_udc_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_udc_scheme FOREIGN KEY (scheme_id)
    REFERENCES schemes(id) ON DELETE CASCADE,
  CONSTRAINT fk_udc_doc FOREIGN KEY (document_id)
    REFERENCES scheme_documents(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 14. contact_messages
CREATE TABLE IF NOT EXISTS contact_messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(180) NOT NULL,
  subject VARCHAR(180) NOT NULL,
  message TEXT NOT NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'NEW',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
