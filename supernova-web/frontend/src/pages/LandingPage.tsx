import React from 'react';
import { Link } from 'react-router-dom';
import {
  TrendingUp,
  Brain,
  Shield,
  Zap,
  DollarSign,
  Users,
  BarChart3,
  Sparkles,
  ArrowRight,
  CheckCircle
} from 'lucide-react';
import { motion } from 'framer-motion';

const LandingPage: React.FC = () => {
  const features = [
    {
      icon: <Brain className="w-8 h-8" />,
      title: "AI-Powered Analysis",
      description: "Claude 4 Sonnet + FinGPT deliver institutional-grade market insights"
    },
    {
      icon: <TrendingUp className="w-8 h-8" />,
      title: "Real-time Insights",
      description: "7 specialized AI agents working 24/7 to analyze market conditions"
    },
    {
      icon: <BarChart3 className="w-8 h-8" />,
      title: "Professional Charts",
      description: "Advanced technical analysis with interactive financial visualizations"
    },
    {
      icon: <Shield className="w-8 h-8" />,
      title: "Risk Management",
      description: "AI-powered portfolio optimization and risk assessment tools"
    },
    {
      icon: <Zap className="w-8 h-8" />,
      title: "Lightning Fast",
      description: "Sub-100ms response times for real-time trading decisions"
    },
    {
      icon: <DollarSign className="w-8 h-8" />,
      title: "90% Cost Savings",
      description: "Bloomberg-quality analysis at a fraction of the cost"
    }
  ];

  const pricingPlans = [
    {
      name: "Free",
      price: "$0",
      description: "Perfect for getting started",
      features: [
        "50 AI queries/month",
        "Basic market data",
        "3 watchlist stocks",
        "Community support"
      ],
      cta: "Start Free",
      popular: false
    },
    {
      name: "Web Pro",
      price: "$29",
      description: "For serious traders",
      features: [
        "Unlimited AI queries",
        "Real-time market data",
        "Advanced portfolio analytics",
        "50 watchlist stocks",
        "Export capabilities",
        "Priority support"
      ],
      cta: "Start 14-Day Free Trial",
      popular: true
    },
    {
      name: "Desktop Pro",
      price: "$99",
      description: "Professional desktop app",
      features: [
        "Everything in Web Pro",
        "Advanced desktop application",
        "Professional charting",
        "7 specialized AI agents",
        "API access",
        "White-label options"
      ],
      cta: "Contact Sales",
      popular: false
    }
  ];

  const stats = [
    { number: "10,000+", label: "Active Users" },
    { number: "500M+", label: "Data Points Analyzed" },
    { number: "99.5%", label: "Uptime" },
    { number: "90%", label: "Cost Savings vs Bloomberg" }
  ];

  return (
    <div className="landing-page">
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-blue-900 via-gray-900 to-purple-900 min-h-screen flex items-center">
        <div className="absolute inset-0 bg-black opacity-20"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <div className="flex items-center justify-center mb-6">
              <Sparkles className="w-12 h-12 text-blue-400 mr-4" />
              <h1 className="text-5xl md:text-7xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                SuperNova AI
              </h1>
            </div>

            <p className="text-xl md:text-2xl text-gray-300 mb-4">
              The Bloomberg Terminal Killer
            </p>

            <p className="text-lg md:text-xl text-gray-400 mb-8 max-w-3xl mx-auto">
              AI-powered financial analysis platform delivering institutional-grade insights
              at 90% less cost than Bloomberg Terminal. Powered by Claude 4 Sonnet and 7 specialized trading agents.
            </p>

            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center mb-12">
              <Link
                to="/register"
                className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-4 rounded-lg font-semibold text-lg transition-colors inline-flex items-center"
              >
                Start Free Trial
                <ArrowRight className="w-5 h-5 ml-2" />
              </Link>

              <Link
                to="/pricing"
                className="border border-gray-600 hover:border-gray-400 text-white px-8 py-4 rounded-lg font-semibold text-lg transition-colors"
              >
                View Pricing
              </Link>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8 mt-16">
              {stats.map((stat, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.8, delay: index * 0.1 }}
                  className="text-center"
                >
                  <div className="text-3xl md:text-4xl font-bold text-blue-400 mb-2">
                    {stat.number}
                  </div>
                  <div className="text-gray-400">{stat.label}</div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-white mb-4">
              Why Choose SuperNova AI?
            </h2>
            <p className="text-xl text-gray-400 max-w-2xl mx-auto">
              Built from the ground up with AI-first architecture to deliver superior
              financial analysis at unprecedented value.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                viewport={{ once: true }}
                className="bg-gray-900 p-6 rounded-lg border border-gray-700 hover:border-blue-500 transition-colors"
              >
                <div className="text-blue-400 mb-4">{feature.icon}</div>
                <h3 className="text-xl font-semibold text-white mb-3">
                  {feature.title}
                </h3>
                <p className="text-gray-400">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Bloomberg Comparison */}
      <section className="py-20 bg-gray-900">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-white mb-4">
              SuperNova AI vs Bloomberg Terminal
            </h2>
            <p className="text-xl text-gray-400">
              See why thousands of professionals are making the switch
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full bg-gray-800 rounded-lg overflow-hidden">
              <thead className="bg-gray-700">
                <tr>
                  <th className="px-6 py-4 text-left text-white font-semibold">Feature</th>
                  <th className="px-6 py-4 text-center text-white font-semibold">SuperNova AI</th>
                  <th className="px-6 py-4 text-center text-white font-semibold">Bloomberg Terminal</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-700">
                <tr>
                  <td className="px-6 py-4 text-gray-300">Annual Cost</td>
                  <td className="px-6 py-4 text-center text-green-400 font-semibold">$348 - $1,188</td>
                  <td className="px-6 py-4 text-center text-red-400 font-semibold">$31,980</td>
                </tr>
                <tr>
                  <td className="px-6 py-4 text-gray-300">AI Analysis</td>
                  <td className="px-6 py-4 text-center"><CheckCircle className="w-6 h-6 text-green-400 mx-auto" /></td>
                  <td className="px-6 py-4 text-center"><CheckCircle className="w-6 h-6 text-green-400 mx-auto" /></td>
                </tr>
                <tr>
                  <td className="px-6 py-4 text-gray-300">Real-time Data</td>
                  <td className="px-6 py-4 text-center"><CheckCircle className="w-6 h-6 text-green-400 mx-auto" /></td>
                  <td className="px-6 py-4 text-center"><CheckCircle className="w-6 h-6 text-green-400 mx-auto" /></td>
                </tr>
                <tr>
                  <td className="px-6 py-4 text-gray-300">Modern Interface</td>
                  <td className="px-6 py-4 text-center"><CheckCircle className="w-6 h-6 text-green-400 mx-auto" /></td>
                  <td className="px-6 py-4 text-center text-gray-500">Legacy UI</td>
                </tr>
                <tr>
                  <td className="px-6 py-4 text-gray-300">Mobile Access</td>
                  <td className="px-6 py-4 text-center"><CheckCircle className="w-6 h-6 text-green-400 mx-auto" /></td>
                  <td className="px-6 py-4 text-center text-gray-500">Limited</td>
                </tr>
                <tr>
                  <td className="px-6 py-4 text-gray-300">API Access</td>
                  <td className="px-6 py-4 text-center"><CheckCircle className="w-6 h-6 text-green-400 mx-auto" /></td>
                  <td className="px-6 py-4 text-center text-gray-500">Restricted</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* Pricing Section */}
      <section className="py-20 bg-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-white mb-4">
              Simple, Transparent Pricing
            </h2>
            <p className="text-xl text-gray-400">
              Choose the plan that fits your trading needs
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {pricingPlans.map((plan, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                viewport={{ once: true }}
                className={`relative bg-gray-900 p-8 rounded-lg border-2 ${
                  plan.popular ? 'border-blue-500' : 'border-gray-700'
                }`}
              >
                {plan.popular && (
                  <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                    <span className="bg-blue-500 text-white px-4 py-1 rounded-full text-sm font-semibold">
                      Most Popular
                    </span>
                  </div>
                )}

                <div className="text-center mb-8">
                  <h3 className="text-2xl font-bold text-white mb-2">{plan.name}</h3>
                  <p className="text-gray-400 mb-4">{plan.description}</p>
                  <div className="text-4xl font-bold text-white mb-1">
                    {plan.price}
                    <span className="text-xl text-gray-400">/month</span>
                  </div>
                </div>

                <ul className="space-y-3 mb-8">
                  {plan.features.map((feature, featureIndex) => (
                    <li key={featureIndex} className="flex items-center text-gray-300">
                      <CheckCircle className="w-5 h-5 text-green-400 mr-3 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>

                <Link
                  to={plan.name === 'Free' ? '/register' : '/register'}
                  className={`block w-full text-center py-3 px-6 rounded-lg font-semibold transition-colors ${
                    plan.popular
                      ? 'bg-blue-600 hover:bg-blue-700 text-white'
                      : 'bg-gray-700 hover:bg-gray-600 text-white'
                  }`}
                >
                  {plan.cta}
                </Link>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-r from-blue-600 to-purple-600">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-4xl font-bold text-white mb-4">
            Ready to Replace Your Bloomberg Terminal?
          </h2>
          <p className="text-xl text-blue-100 mb-8">
            Join thousands of traders who've already made the switch to SuperNova AI.
            Start your free trial today and experience the future of financial analysis.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              to="/register"
              className="bg-white text-blue-600 px-8 py-4 rounded-lg font-semibold text-lg hover:bg-gray-100 transition-colors inline-flex items-center justify-center"
            >
              Start Free Trial
              <ArrowRight className="w-5 h-5 ml-2" />
            </Link>

            <Link
              to="/pricing"
              className="border-2 border-white text-white px-8 py-4 rounded-lg font-semibold text-lg hover:bg-white hover:text-blue-600 transition-colors"
            >
              View All Plans
            </Link>
          </div>

          <p className="text-blue-100 mt-6 text-sm">
            No credit card required • 14-day free trial • Cancel anytime
          </p>
        </div>
      </section>
    </div>
  );
};

export default LandingPage;