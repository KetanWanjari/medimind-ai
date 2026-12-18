/** Patient Health Insights Page */
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { format, parseISO, subMonths, startOfMonth, endOfMonth } from 'date-fns';
import {
  Activity,
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  Brain,
  FileText,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { AIAssessment, VitalSigns } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
} from 'recharts';

const vitalsConfig = [
  { key: 'heart_rate_bpm', label: 'Heart Rate (bpm)', color: '#ef4444', unit: 'bpm', min: 40, max: 120 },
  { key: 'systolic_bp_mmhg', label: 'Systolic BP (mmHg)', color: '#3b82f6', unit: 'mmHg', min: 80, max: 180 },
  { key: 'diastolic_bp_mmhg', label: 'Diastolic BP (mmHg)', color: '#06b6d4', unit: 'mmHg', min: 50, max: 120 },
  { key: 'temperature_celsius', label: 'Temperature (°C)', color: '#f59e0b', unit: '°C', min: 35, max: 40 },
  { key: 'oxygen_saturation_pct', label: 'O₂ Saturation (%)', color: '#14b8a6', unit: '%', min: 90, max: 100 },
  { key: 'weight_kg', label: 'Weight (kg)', color: '#8b5cf6', unit: 'kg', min: 40, max: 150 },
];

export function PatientHealthInsights() {
  const [selectedVital, setSelectedVital] = useState(vitalsConfig[0].key);
  const [timeRange, setTimeRange] = useState<'1m' | '3m' | '6m' | '1y'>('3m');

  const { data: assessments, isLoading: assessmentsLoading } = useQuery({
    queryKey: ['patientAIAssessments'],
    queryFn: () => api.get<AIAssessment[]>('/patients/ai-assessments'),
  });

  const { data: vitals, isLoading: vitalsLoading } = useQuery({
    queryKey: ['patientVitals', timeRange],
    queryFn: () => api.get<VitalSigns[]>('/patients/vitals/history', {
      params: { time_range: timeRange },
    }),
  });

  // Process vitals data for charts
  const chartData = vitals?.map((v) => ({
    date: format(parseISO(v.recorded_at), 'MMM d'),
    timestamp: v.recorded_at,
    ...v,
  })) || [];

  const selectedVitalConfig = vitalsConfig.find(v => v.key === selectedVital);
  const vitalValues = chartData
    .filter(d => d[selectedVital] !== null && d[selectedVital] !== undefined)
    .map(d => ({
      date: d.date,
      value: d[selectedVital] as number,
    }));

  const latestVital = chartData.find(d => d[selectedVital] !== null && d[selectedVital] !== undefined);

  const trendDirection = vitalValues.length >= 2
    ? vitalValues[vitalValues.length - 1].value > vitalValues[0].value
      ? 'up'
      : vitalValues[vitalValues.length - 1].value < vitalValues[0].value
        ? 'down'
        : 'stable'
    : 'stable';

  if (assessmentsLoading || vitalsLoading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => <SkeletonCard key={i} />)}
        </div>
        <SkeletonCard className="h-96" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Health Insights</h1>
          <p className="text-gray-600">AI-powered analysis of your health data and trends</p>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value as typeof timeRange)}
            className="input w-auto"
          >
            <option value="1m">Last Month</option>
            <option value="3m">Last 3 Months</option>
            <option value="6m">Last 6 Months</option>
            <option value="1y">Last Year</option>
          </select>
          <button className="btn-secondary btn-icon" title="Refresh data">
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* AI Assessments */}
      <div className="card">
        <div className="card-header flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Brain className="w-5 h-5 text-primary-600" />
            AI Health Assessments
          </h3>
          <span className="text-sm text-gray-500">
            {assessments?.length || 0} assessments
          </span>
        </div>
        <div className="card-body">
          {assessments && assessments.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {assessments.slice(0, 6).map((assessment) => (
                <div
                  key={assessment.id}
                  className={`p-4 rounded-lg border ${
                    assessment.risk_category === 'high' ? 'border-red-200 bg-red-50' :
                    assessment.risk_category === 'medium' ? 'border-yellow-200 bg-yellow-50' :
                    'border-green-200 bg-green-50'
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium px-2 py-1 rounded-full bg-primary-100 text-primary-700">
                      {assessment.assessment_type.replace('_', ' ')}
                    </span>
                    {assessment.risk_category && (
                      <span className={`text-xs font-medium px-2 py-1 rounded-full ${
                        assessment.risk_category === 'high' ? 'bg-red-100 text-red-700' :
                        assessment.risk_category === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                        'bg-green-100 text-green-700'
                      }`}>
                        {assessment.risk_category} risk
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-gray-600 mb-2">
                    {assessment.explanation?.summary || 'AI-generated health insight based on your data'}
                  </p>
                  <div className="flex items-center justify-between text-xs text-gray-500 mb-2">
                    <span>Model: {assessment.model_name} v{assessment.model_version}</span>
                    <span>Confidence: {Math.round((assessment.confidence_score || 0) * 100)}%</span>
                  </div>
                  <div className="flex items-center gap-2 text-xs text-gray-400">
                    <AlertTriangle className="w-3 h-3" />
                    <span>For informational purposes only. Consult your healthcare provider.</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              <Brain className="w-12 h-12 mx-auto text-gray-300 mb-3" />
              <p>No AI assessments available yet</p>
              <p className="text-sm">Complete a health checkup to generate insights</p>
            </div>
          )}
        </div>
      </div>

      {/* Vital Signs Trends */}
      <div className="card">
        <div className="card-header flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <Activity className="w-5 h-5 text-teal-600" />
            Vital Signs Trends
          </h3>
          <div className="flex items-center gap-2">
            <select
              value={selectedVital}
              onChange={(e) => setSelectedVital(e.target.value)}
              className="input w-auto"
            >
              {vitalsConfig.map((v) => (
                <option key={v.key} value={v.key}>{v.label}</option>
              ))}
            </select>
          </div>
        </div>
        <div className="card-body">
          {vitalValues.length > 0 ? (
            <div className="h-96">
              <div className="grid grid-cols-4 gap-4 mb-6">
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-500">Current</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {latestVital?.[selectedVital]} {selectedVitalConfig?.unit}
                  </p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-500">Average</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {(vitalValues.reduce((sum, d) => sum + d.value, 0) / vitalValues.length).toFixed(1)}
                    {selectedVitalConfig?.unit}
                  </p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-500">Min / Max</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {Math.min(...vitalValues.map(d => d.value)).toFixed(1)} / {Math.max(...vitalValues.map(d => d.value)).toFixed(1)}
                    {selectedVitalConfig?.unit}
                  </p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg flex items-center gap-2">
                  <p className="text-sm text-gray-500">Trend</p>
                  <div className="flex items-center gap-2">
                    {trendDirection === 'up' && <TrendingUp className="w-6 h-6 text-red-500" />}
                    {trendDirection === 'down' && <TrendingDown className="w-6 h-6 text-green-500" />}
                    {trendDirection === 'stable' && <Activity className="w-6 h-6 text-gray-500" />}
                    <span className="font-medium text-gray-900 capitalize">{trendDirection}</span>
                  </div>
                </div>
              </div>

              <ResponsiveContainer width="100%" height="300">
                <AreaChart data={vitalValues}>
                  <defs>
                    <linearGradient id="colorVital" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor={selectedVitalConfig?.color} stopOpacity={0.3}/>
                      <stop offset="95%" stopColor={selectedVitalConfig?.color} stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                  <XAxis dataKey="date" stroke="#9ca3af" fontSize={12} />
                  <YAxis stroke="#9ca3af" fontSize={12} domain={[selectedVitalConfig?.min, selectedVitalConfig?.max]} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'white',
                      border: '1px solid #e5e7eb',
                      borderRadius: '8px',
                      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                    }}
                    labelStyle={{ color: '#374151', fontWeight: 'bold' }}
                    formatter={(value: number) => [`${value} ${selectedVitalConfig?.unit}`, selectedVitalConfig?.label]}
                  />
                  <Area
                    type="monotone"
                    dataKey="value"
                    stroke={selectedVitalConfig?.color}
                    strokeWidth={2}
                    fillOpacity={1}
                    fill="url(#colorVital)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="text-center py-12 text-gray-500">
              <Activity className="w-12 h-12 mx-auto text-gray-300 mb-3" />
              <p>No vital signs data available for the selected period</p>
            </div>
          )}
        </div>
      </div>

      {/* All Vitals Overview */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-lg font-semibold text-gray-900">All Vitals Overview</h3>
        </div>
        <div className="card-body">
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {vitalsConfig.map((config) => {
              const values = chartData
                .filter(d => d[config.key] !== null && d[config.key] !== undefined)
                .map(d => d[config.key] as number);
              const latest = chartData.find(d => d[config.key] !== null && d[config.key] !== undefined);
              const avg = values.length > 0 ? values.reduce((a, b) => a + b, 0) / values.length : 0;

              return (
                <div key={config.key} className="p-4 bg-gray-50 rounded-lg">
                  <div className="flex items-center gap-2 mb-2">
                    <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ backgroundColor: `${config.color}20` }}>
                      <Activity className="w-4 h-4" style={{ color: config.color }} />
                    </div>
                    <span className="text-sm font-medium text-gray-700">{config.label}</span>
                  </div>
                  {latest ? (
                    <div className="space-y-1">
                      <p className="text-2xl font-bold text-gray-900" style={{ color: config.color }}>
                        {latest[config.key]} {config.unit}
                      </p>
                      <p className="text-xs text-gray-500">Avg: {avg.toFixed(1)} {config.unit}</p>
                    </div>
                  ) : (
                    <p className="text-gray-400 text-sm">No data</p>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}