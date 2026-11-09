import React, { useState } from 'react';

const ContactPage = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: ''
  });
  const [submitted, setSubmitted] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // In a real application, you would send this data to your backend
    console.log('Form submitted:', formData);
    setSubmitted(true);

    // Reset form after submission
    setFormData({
      name: '',
      email: '',
      subject: '',
      message: ''
    });

    // Reset submission status after 3 seconds
    setTimeout(() => {
      setSubmitted(false);
    }, 3000);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-8 text-center" style={{ color: '#1A1A1E' }}>Contact Us</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div className="rounded-xl p-8" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
          <h2 className="text-2xl font-bold mb-6" style={{ color: '#6C63FF' }}>Get in Touch</h2>

          <div className="space-y-6">
            <div className="flex items-start">
              <div className="mr-4 mt-1" style={{ color: '#6C63FF', fontSize: '1.5rem' }}>
                <i className="fas fa-map-marker-alt"></i>
              </div>
              <div>
                <h3 className="text-lg font-semibold" style={{ color: '#1A1A1E' }}>Our Location</h3>
                <p className="mt-1" style={{ color: '#5E5E61' }}>
                  Career Assessment System<br />
                  Tech Innovation Hub<br />
                  San Francisco, CA 94103
                </p>
              </div>
            </div>

            <div className="flex items-start">
              <div className="mr-4 mt-1" style={{ color: '#2ECC71', fontSize: '1.5rem' }}>
                <i className="fas fa-phone-alt"></i>
              </div>
              <div>
                <h3 className="text-lg font-semibold" style={{ color: '#1A1A1E' }}>Phone Number</h3>
                <p className="mt-1" style={{ color: '#5E5E61' }}>
                  +1 (555) 123-4567
                </p>
              </div>
            </div>

            <div className="flex items-start">
              <div className="mr-4 mt-1" style={{ color: '#F39C12', fontSize: '1.5rem' }}>
                <i className="fas fa-envelope"></i>
              </div>
              <div>
                <h3 className="text-lg font-semibold" style={{ color: '#1A1A1E' }}>Email Address</h3>
                <p className="mt-1" style={{ color: '#5E5E61' }}>
                  support@careerassessment.com<br />
                  info@careerassessment.com
                </p>
              </div>
            </div>

            <div className="flex items-start">
              <div className="mr-4 mt-1" style={{ color: '#6C63FF', fontSize: '1.5rem' }}>
                <i className="fas fa-laptop-code"></i>
              </div>
              <div>
                <h3 className="text-lg font-semibold" style={{ color: '#1A1A1E' }}>Technical Support</h3>
                <p className="mt-1" style={{ color: '#5E5E61' }}>
                  For coding assessment issues<br />
                  tech-support@careerassessment.com
                </p>
              </div>
            </div>

            <div className="flex items-start">
              <div className="mr-4 mt-1" style={{ color: '#2ECC71', fontSize: '1.5rem' }}>
                <i className="fas fa-comments"></i>
              </div>
              <div>
                <h3 className="text-lg font-semibold" style={{ color: '#1A1A1E' }}>Non-Technical Assessment</h3>
                <p className="mt-1" style={{ color: '#5E5E61' }}>
                  For non-technical assessment questions<br />
                  non-technical@careerassessment.com
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="rounded-xl p-8" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
          <h2 className="text-2xl font-bold mb-6" style={{ color: '#6C63FF' }}>Send us a Message</h2>

          {submitted ? (
            <div className="rounded-lg p-4 mb-6 text-center" style={{ backgroundColor: 'rgba(46, 204, 113, 0.1)', border: '1px solid #2ECC71', color: '#2ECC71' }}>
              <i className="fas fa-check-circle text-2xl mb-2"></i>
              <h3 className="text-lg font-semibold">Message Sent Successfully!</h3>
              <p className="mt-1" style={{ color: '#5E5E61' }}>
                We'll get back to you as soon as possible.
              </p>
            </div>
          ) : null}

          <form onSubmit={handleSubmit}>
            <div className="mb-5">
              <label htmlFor="name" className="block text-sm font-medium mb-2" style={{ color: '#5E5E61' }}>
                Full Name
              </label>
              <input
                type="text"
                id="name"
                name="name"
                value={formData.name}
                onChange={handleChange}
                required
                className="w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                placeholder="Your Name"
              />
            </div>

            <div className="mb-5">
              <label htmlFor="email" className="block text-sm font-medium mb-2" style={{ color: '#5E5E61' }}>
                Email Address
              </label>
              <input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                required
                className="w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                placeholder="your.email@example.com"
              />
            </div>

            <div className="mb-5">
              <label htmlFor="subject" className="block text-sm font-medium mb-2" style={{ color: '#5E5E61' }}>
                Subject
              </label>
              <input
                type="text"
                id="subject"
                name="subject"
                value={formData.subject}
                onChange={handleChange}
                required
                className="w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                placeholder="Subject"
              />
            </div>

            <div className="mb-5">
              <label htmlFor="message" className="block text-sm font-medium mb-2" style={{ color: '#5E5E61' }}>
                Message
              </label>
              <textarea
                id="message"
                name="message"
                rows="5"
                value={formData.message}
                onChange={handleChange}
                required
                className="w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                placeholder="Your message here..."
              ></textarea>
            </div>

            <button
              type="submit"
              className="w-full py-3 rounded-lg font-semibold transition-all duration-300 transform hover:scale-[1.02]"
              style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
            >
              Send Message
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default ContactPage;