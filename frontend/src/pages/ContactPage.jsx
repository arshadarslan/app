import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Mail, MapPin, Phone, Send, Linkedin, Dribbble, Twitter, Github, Check, ArrowUpRight, Sparkles } from 'lucide-react';
import axios from 'axios';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { Label } from '../components/ui/label';
import { personalInfo } from '../data/mock';
import { useToast } from '../hooks/use-toast';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ContactPage = () => {
  const { toast } = useToast();
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    message: '',
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [errors, setErrors] = useState({});
  const [focusedField, setFocusedField] = useState(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('animate');
          }
        });
      },
      { threshold: 0.1 }
    );

    document.querySelectorAll('.reveal-on-scroll').forEach((el) => observer.observe(el));

    return () => observer.disconnect();
  }, []);

  const validateForm = () => {
    const newErrors = {};
    if (!formData.name.trim()) newErrors.name = 'Name is required';
    if (!formData.email.trim()) newErrors.email = 'Email is required';
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) newErrors.email = 'Invalid email';
    if (!formData.message.trim()) newErrors.message = 'Message is required';
    else if (formData.message.trim().length < 10) newErrors.message = 'Message too short';
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) setErrors((prev) => ({ ...prev, [name]: '' }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validateForm()) return;

    setIsSubmitting(true);
    try {
      const response = await axios.post(`${API}/contact`, {
        name: formData.name,
        email: formData.email,
        message: formData.message
      });
      
      if (response.data.success) {
        setIsSubmitted(true);
        setFormData({ name: '', email: '', message: '' });
        toast({ title: 'Message sent!', description: response.data.message || "I'll get back to you soon." });
      }
    } catch (error) {
      console.error('Contact form error:', error);
      const errorMessage = error.response?.data?.detail || 'Please try again later.';
      toast({ title: 'Error', description: errorMessage, variant: 'destructive' });
    } finally {
      setIsSubmitting(false);
    }
  };

  const socialLinks = [
    { icon: Linkedin, href: personalInfo.social.linkedin, label: 'LinkedIn' },
    { icon: Dribbble, href: personalInfo.social.dribbble, label: 'Dribbble' },
    { icon: Twitter, href: personalInfo.social.twitter, label: 'Twitter' },
    { icon: Github, href: personalInfo.social.github, label: 'GitHub' },
  ];

  return (
    <div className="relative">
      <div className="gradient-bg" />
      <div className="grid-bg" />
      <div className="noise-overlay" />

      {/* Header */}
      <section className="pt-32 pb-16">
        <div className="max-w-7xl mx-auto px-6 lg:px-10">
          <div className="max-w-3xl">
            <span 
              className="inline-block px-4 py-1.5 rounded-full bg-[#00ff88]/10 text-[#00ff88] text-sm font-medium mb-6"
              style={{ animation: 'fadeUp 0.8s 0.1s cubic-bezier(0.16, 1, 0.3, 1) forwards', opacity: 0, transform: 'translateY(20px)' }}
            >
              Get in Touch
            </span>
            <h1 
              className="text-5xl lg:text-7xl font-bold text-white leading-tight mb-6"
              style={{ animation: 'fadeUp 1s 0.2s cubic-bezier(0.16, 1, 0.3, 1) forwards', opacity: 0, transform: 'translateY(40px)' }}
            >
              Let's Start a{' '}
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#00ff88] to-[#7c3aed]">Project</span>
            </h1>
            <p 
              className="text-white/50 text-xl leading-relaxed"
              style={{ animation: 'fadeUp 1s 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards', opacity: 0, transform: 'translateY(20px)' }}
            >
              Have a project in mind? I'd love to hear about it. Send me a message and I'll get back to you within 24-48 hours.
            </p>
          </div>
        </div>
      </section>

      {/* Main Content */}
      <section className="pb-32">
        <div className="max-w-7xl mx-auto px-6 lg:px-10">
          <div className="grid lg:grid-cols-5 gap-12 lg:gap-20">
            {/* Contact Info */}
            <div className="lg:col-span-2 space-y-10">
              <div className="reveal-on-scroll stagger-children">
                <h2 className="text-2xl font-bold text-white mb-8">Contact Info</h2>
                <div className="space-y-6">
                  {[
                    { icon: Mail, label: 'Email', value: personalInfo.email, href: `mailto:${personalInfo.email}` },
                    { icon: Phone, label: 'Phone', value: personalInfo.phone, href: `tel:${personalInfo.phone}` },
                    { icon: MapPin, label: 'Location', value: personalInfo.location },
                  ].map((item) => (
                    <a
                      key={item.label}
                      href={item.href}
                      className="group flex items-start gap-4"
                    >
                      <div className="w-14 h-14 rounded-2xl bg-white/5 flex items-center justify-center group-hover:bg-[#00ff88]/10 transition-colors">
                        <item.icon className="w-6 h-6 text-[#00ff88]" />
                      </div>
                      <div>
                        <p className="text-white/40 text-sm mb-1">{item.label}</p>
                        <p className="text-white font-medium group-hover:text-[#00ff88] transition-colors">
                          {item.value}
                        </p>
                      </div>
                    </a>
                  ))}
                </div>
              </div>

              <div className="reveal-on-scroll stagger-children">
                <h2 className="text-2xl font-bold text-white mb-6">Follow Me</h2>
                <div className="flex items-center gap-3">
                  {socialLinks.map((social) => (
                    <a
                      key={social.label}
                      href={social.href}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="group w-14 h-14 rounded-2xl bg-white/5 flex items-center justify-center text-white/40 hover:bg-[#00ff88] hover:text-black transition-all duration-300"
                    >
                      <social.icon size={22} />
                    </a>
                  ))}
                </div>
              </div>

              <div className="reveal-on-scroll stagger-children glass-card p-6">
                <div className="flex items-center gap-3 mb-4">
                  <Sparkles className="text-[#00ff88]" size={20} />
                  <h3 className="text-white font-bold">Availability</h3>
                </div>
                <p className="text-white/50 text-sm leading-relaxed mb-4">
                  Currently available for freelance projects and full-time opportunities.
                </p>
                <div className="flex items-center gap-2">
                  <span className="relative flex h-3 w-3">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
                  </span>
                  <span className="text-green-400 text-sm font-medium">Available for new projects</span>
                </div>
              </div>
            </div>

            {/* Contact Form */}
            <div className="lg:col-span-3">
              <div 
                className="glass-card p-8 lg:p-12"
                style={{ animation: 'fadeUp 1s 0.4s cubic-bezier(0.16, 1, 0.3, 1) forwards', opacity: 0, transform: 'translateY(40px)' }}
              >
                {isSubmitted ? (
                  <div className="text-center py-16">
                    <div className="w-24 h-24 mx-auto mb-8 rounded-full bg-[#00ff88]/20 flex items-center justify-center">
                      <Check className="w-12 h-12 text-[#00ff88]" />
                    </div>
                    <h3 className="text-3xl font-bold text-white mb-4">Message Sent!</h3>
                    <p className="text-white/50 mb-8">Thank you for reaching out. I'll get back to you soon.</p>
                    <button
                      onClick={() => setIsSubmitted(false)}
                      className="px-8 py-4 bg-white/5 border border-white/20 text-white rounded-full font-semibold hover:border-[#00ff88] hover:text-[#00ff88] transition-all"
                    >
                      Send Another Message
                    </button>
                  </div>
                ) : (
                  <form onSubmit={handleSubmit} className="space-y-8">
                    <div>
                      <Label htmlFor="name" className="text-white mb-3 block text-sm font-medium">
                        Your Name <span className="text-[#00ff88]">*</span>
                      </Label>
                      <Input
                        id="name"
                        name="name"
                        value={formData.name}
                        onChange={handleChange}
                        onFocus={() => setFocusedField('name')}
                        onBlur={() => setFocusedField(null)}
                        placeholder="John Doe"
                        className={`bg-white/5 border-white/10 text-white placeholder:text-white/30 h-14 rounded-xl focus:border-[#00ff88] focus:ring-[#00ff88]/20 transition-all ${
                          errors.name ? 'border-red-500' : ''
                        } ${focusedField === 'name' ? 'bg-white/10' : ''}`}
                      />
                      {errors.name && <p className="text-red-400 text-sm mt-2">{errors.name}</p>}
                    </div>

                    <div>
                      <Label htmlFor="email" className="text-white mb-3 block text-sm font-medium">
                        Your Email <span className="text-[#00ff88]">*</span>
                      </Label>
                      <Input
                        id="email"
                        name="email"
                        type="email"
                        value={formData.email}
                        onChange={handleChange}
                        onFocus={() => setFocusedField('email')}
                        onBlur={() => setFocusedField(null)}
                        placeholder="john@example.com"
                        className={`bg-white/5 border-white/10 text-white placeholder:text-white/30 h-14 rounded-xl focus:border-[#00ff88] focus:ring-[#00ff88]/20 transition-all ${
                          errors.email ? 'border-red-500' : ''
                        } ${focusedField === 'email' ? 'bg-white/10' : ''}`}
                      />
                      {errors.email && <p className="text-red-400 text-sm mt-2">{errors.email}</p>}
                    </div>

                    <div>
                      <Label htmlFor="message" className="text-white mb-3 block text-sm font-medium">
                        Your Message <span className="text-[#00ff88]">*</span>
                      </Label>
                      <Textarea
                        id="message"
                        name="message"
                        value={formData.message}
                        onChange={handleChange}
                        onFocus={() => setFocusedField('message')}
                        onBlur={() => setFocusedField(null)}
                        placeholder="Tell me about your project..."
                        rows={6}
                        className={`bg-white/5 border-white/10 text-white placeholder:text-white/30 rounded-xl focus:border-[#00ff88] focus:ring-[#00ff88]/20 resize-none transition-all ${
                          errors.message ? 'border-red-500' : ''
                        } ${focusedField === 'message' ? 'bg-white/10' : ''}`}
                      />
                      {errors.message && <p className="text-red-400 text-sm mt-2">{errors.message}</p>}
                    </div>

                    <button
                      type="submit"
                      disabled={isSubmitting}
                      className="group w-full px-8 py-5 bg-[#00ff88] text-black rounded-full font-semibold text-lg hover:shadow-[0_0_40px_rgba(0,255,136,0.4)] transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {isSubmitting ? (
                        <span className="flex items-center justify-center gap-3">
                          <span className="w-5 h-5 border-2 border-black/30 border-t-black rounded-full animate-spin" />
                          Sending...
                        </span>
                      ) : (
                        <span className="flex items-center justify-center gap-2">
                          Send Message
                          <Send size={20} className="group-hover:translate-x-1 transition-transform" />
                        </span>
                      )}
                    </button>
                  </form>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default ContactPage;
