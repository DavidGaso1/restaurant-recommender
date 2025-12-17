import React from 'react';
import PolicyPage from './PolicyPage';

export const PrivacyPolicy = () => (
  <PolicyPage title="Privacy Policy" lastUpdated="November 23, 2025">
    <h3>1. Introduction</h3>
    <p>At NutriDine, we take your privacy seriously. This Privacy Policy explains how we collect, use, disclose, and safeguard your information when you visit our website and use our mobile application.</p>
    
    <h3>2. Information We Collect</h3>
    <p>We collect information that you provide directly to us, such as when you create an account, update your profile, or communicate with us. This may include:</p>
    <ul>
      <li>Name and contact information</li>
      <li>Dietary preferences and allergies</li>
      <li>Health goals and physical data (if you opt-in)</li>
      <li>Payment information</li>
    </ul>

    <h3>3. How We Use Your Information</h3>
    <p>We use the information we collect to:</p>
    <ul>
      <li>Provide, maintain, and improve our services</li>
      <li>Personalize your experience and deliver relevant food recommendations</li>
      <li>Process transactions and send related information</li>
      <li>Communicate with you about products, services, and events</li>
    </ul>

    <h3>4. Data Security</h3>
    <p>We implement appropriate technical and organizational measures to protect the security of your personal information.</p>
  </PolicyPage>
);

export const TermsOfService = () => (
  <PolicyPage title="Terms of Service" lastUpdated="November 23, 2025">
    <h3>1. Acceptance of Terms</h3>
    <p>By accessing or using NutriDine, you agree to be bound by these Terms of Service and all applicable laws and regulations.</p>

    <h3>2. Use License</h3>
    <p>Permission is granted to temporarily download one copy of the materials (information or software) on NutriDine's website for personal, non-commercial transitory viewing only.</p>

    <h3>3. User Account</h3>
    <p>To access certain features of the platform, you may be required to create an account. You are responsible for maintaining the confidentiality of your account and password.</p>

    <h3>4. Disclaimer</h3>
    <p>The materials on NutriDine's website are provided on an 'as is' basis. NutriDine makes no warranties, expressed or implied, and hereby disclaims and negates all other warranties including, without limitation, implied warranties or conditions of merchantability, fitness for a particular purpose, or non-infringement of intellectual property or other violation of rights.</p>
  </PolicyPage>
);

export const CookiesPolicy = () => (
  <PolicyPage title="Cookies Policy" lastUpdated="November 23, 2025">
    <h3>1. What Are Cookies</h3>
    <p>Cookies are small text files that are placed on your computer or mobile device when you visit a website. They are widely used to make websites work more efficiently and provide information to the owners of the site.</p>

    <h3>2. How We Use Cookies</h3>
    <p>We use cookies to:</p>
    <ul>
      <li>Remember your login status</li>
      <li>Understand how you use our site</li>
      <li>Personalize content and ads</li>
      <li>Improve site performance</li>
    </ul>

    <h3>3. Your Choices</h3>
    <p>You can control and/or delete cookies as you wish. You can delete all cookies that are already on your computer and you can set most browsers to prevent them from being placed.</p>
  </PolicyPage>
);

export const PaymentPolicy = () => (
  <PolicyPage title="Payment Policy" lastUpdated="November 23, 2025">
    <h3>1. Payment Methods</h3>
    <p>We accept major credit cards (Visa, MasterCard, American Express) and digital wallets (Apple Pay, Google Pay). All payments are processed securely through our third-party payment processors.</p>

    <h3>2. Billing</h3>
    <p>Charges for our services will be billed to your payment method at the time of purchase. Subscription fees are billed in advance on a recurring basis.</p>

    <h3>3. Failed Transactions</h3>
    <p>If a transaction fails, we will notify you immediately. In cases of network issues where a transaction is pending, we will verify the status and update your account accordingly. Your funds are safe with us.</p>
  </PolicyPage>
);

export const RefundPolicy = () => (
  <PolicyPage title="Refund Policy" lastUpdated="November 23, 2025">
    <h3>1. Eligibility for Refunds</h3>
    <p>We offer refunds in the following situations:</p>
    <ul>
      <li>Order was not delivered</li>
      <li>Order was significantly different from description</li>
      <li>Quality issues with the food</li>
    </ul>

    <h3>2. Processing Time</h3>
    <p>Refunds are typically processed within 5-7 business days and credited back to the original payment method.</p>

    <h3>3. How to Request a Refund</h3>
    <p>To request a refund, please contact our support team through the Help Center or email support@nutridine.com with your order details.</p>
  </PolicyPage>
);

export const SecurityPolicy = () => (
  <PolicyPage title="Security Policy" lastUpdated="November 23, 2025">
    <h3>1. Our Commitment</h3>
    <p>We are committed to protecting your data. We use industry-standard encryption and security practices to safeguard your personal and financial information.</p>

    <h3>2. Data Encryption</h3>
    <p>All data transmitted between your device and our servers is encrypted using SSL/TLS protocols. Sensitive data at rest is also encrypted.</p>

    <h3>3. Vulnerability Reporting</h3>
    <p>If you discover a security vulnerability in our platform, please report it to security@nutridine.com. We appreciate your help in keeping our community safe.</p>
  </PolicyPage>
);
