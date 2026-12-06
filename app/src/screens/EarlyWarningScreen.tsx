import React, { useEffect, useState } from 'react';
import { View, StyleSheet, ScrollView, ActivityIndicator, TouchableOpacity } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { AlertTriangle, Clock, RefreshCcw } from 'lucide-react-native';
import { Text } from '../components/AppText';
import { colors, typography, spacing, radii, elevation } from '../theme/tokens';
import { useI18n } from '../i18n/context';
import { getEarlyWarningList, EarlyWarningSupplier } from '../api/ai';
import GradientHeader from '../components/GradientHeader';
import { tr } from '../i18n/tr';

export default function EarlyWarningScreen() {
  const { lang } = useI18n();
  const navigation = useNavigation();

  const [loading, setLoading] = useState(true);
  const [suppliers, setSuppliers] = useState<EarlyWarningSupplier[]>([]);
  const [error, setError] = useState(false);

  const fetchWarnings = async () => {
    setLoading(true);
    setError(false);
    try {
      const data = await getEarlyWarningList();
      setSuppliers(data.suppliers || []);
    } catch {
      setError(true);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWarnings();
  }, []);

  const totalRisk = suppliers.reduce((acc, curr) => acc + curr.estimated_itc_at_risk, 0);

  return (
    <View style={styles.root}>
      <GradientHeader 
        title={tr(lang, 'GSTR-2A अर्ली वार्निंग', 'GSTR-2A Early Warning', 'GSTR-2A पूर्वसूचना')} 
        onBack={() => navigation.goBack()} 
      />

      {loading ? (
        <View style={styles.centered}>
          <ActivityIndicator size="large" color={colors.primary} />
          <Text style={styles.loadingText}>
            {tr(lang, 'सप्लायर फाइलिंग चेक कर रहे हैं...', 'Checking supplier filings...', 'सप्लायर filing तपासत आहोत...')}
          </Text>
        </View>
      ) : error ? (
        <View style={styles.centered}>
          <AlertTriangle size={48} color={colors.severity.blocked} />
          <Text style={styles.errorText}>
            {tr(lang, 'डेटा लोड नहीं हो पाया।', 'Could not load early warnings.', 'माहिती लोड झाली नाही.')}
          </Text>
          <TouchableOpacity style={styles.retryBtn} onPress={fetchWarnings}>
            <RefreshCcw size={16} color="#fff" />
            <Text style={styles.retryBtnText}>{tr(lang, 'फिर से कोशिश करें', 'Retry', 'पुन्हा प्रयत्न करा')}</Text>
          </TouchableOpacity>
        </View>
      ) : (
        <ScrollView contentContainerStyle={styles.content}>
          <View style={styles.summaryCard}>
            <View style={styles.summaryHeader}>
              <Clock size={24} color={colors.severity.blocked} />
              <Text style={styles.summaryTitle}>
                {tr(lang, '14 तारीख की डेडलाइन से पहले', 'Before the 14th Deadline', '14 तारखेच्या मुदतीपूर्वी')}
              </Text>
            </View>
            <Text style={styles.summaryBody}>
              {tr(lang, `${suppliers.length} सप्लायर्स ने अभी तक फाइल नहीं किया है। अगर वे फाइल नहीं करते हैं, तो आपका ₹${totalRisk.toFixed(2)} का ITC ब्लॉक हो सकता है।`, `${suppliers.length} suppliers haven't filed yet. If left unresolved, ₹${totalRisk.toFixed(2)} in ITC could be blocked.`, `${suppliers.length} सप्लायर्सनी अजून file केलेले नाही. त्यांनी file न केल्यास तुमचे ₹${totalRisk.toFixed(2)} चे ITC अडकू शकते.`)}
            </Text>
          </View>

          <Text style={styles.sectionTitle}>
            {tr(lang, 'पेंडिंग सप्लायर्स', 'Pending Suppliers', 'Pending सप्लायर्स')}
          </Text>

          {suppliers.length === 0 ? (
            <View style={styles.emptyState}>
              <Text style={styles.emptyText}>
                {tr(lang, 'सभी सप्लायर्स ने फाइल कर दिया है।', 'All suppliers appear to have filed.', 'सर्व सप्लायर्सनी file केले आहे.')}
              </Text>
            </View>
          ) : (
            suppliers.map((s, idx) => (
              <View key={idx} style={styles.supplierCard}>
                <View style={styles.supplierInfo}>
                  <Text style={styles.supplierName} numberOfLines={1}>{s.supplier_name}</Text>
                  <Text style={styles.supplierGstin}>{s.supplier_gstin}</Text>
                  <Text style={styles.invoiceCount}>
                    {tr(lang, `${s.unfiled_count} इनवॉइस पेंडिंग`, `${s.unfiled_count} invoices pending`, `${s.unfiled_count} invoices pending`)}
                  </Text>
                </View>
                <View style={styles.riskBadge}>
                  <Text style={styles.riskAmount}>₹{s.estimated_itc_at_risk.toFixed(2)}</Text>
                  <Text style={styles.riskLabel}>{tr(lang, 'ITC रिस्क', 'ITC Risk', 'ITC धोका')}</Text>
                </View>
              </View>
            ))
          )}
        </ScrollView>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.background },
  centered: { flex: 1, justifyContent: 'center', alignItems: 'center', padding: spacing.xl },
  loadingText: { ...typography.body, color: colors.inkMuted, marginTop: spacing.md },
  errorText: { ...typography.body, color: colors.ink, marginTop: spacing.md, marginBottom: spacing.md },
  retryBtn: {
    flexDirection: 'row', alignItems: 'center', gap: 8,
    backgroundColor: colors.primary,
    paddingHorizontal: spacing.md, paddingVertical: spacing.sm,
    borderRadius: radii.button,
  },
  retryBtnText: { ...typography.bodyBold, color: '#fff' },
  
  content: { padding: spacing.md, paddingBottom: spacing.xl },
  summaryCard: {
    backgroundColor: colors.severity.blockedBg,
    borderRadius: radii.card,
    padding: spacing.md,
    marginBottom: spacing.lg,
    borderWidth: 1,
    borderColor: 'rgba(211, 47, 47, 0.2)',
  },
  summaryHeader: { flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: spacing.sm },
  summaryTitle: { ...typography.heading2, color: colors.severity.blocked },
  summaryBody: { ...typography.body, color: colors.ink, lineHeight: 22 },

  sectionTitle: { ...typography.heading2, color: colors.ink, marginBottom: spacing.sm, marginLeft: 4 },
  emptyState: { padding: spacing.xl, alignItems: 'center' },
  emptyText: { ...typography.body, color: colors.inkMuted },

  supplierCard: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: colors.surface,
    borderRadius: radii.card,
    padding: spacing.md,
    marginBottom: spacing.sm,
    borderWidth: 1,
    borderColor: colors.border,
    ...elevation.soft,
  },
  supplierInfo: { flex: 1, paddingRight: spacing.sm },
  supplierName: { ...typography.bodyBold, color: colors.ink, marginBottom: 2 },
  supplierGstin: { ...typography.caption, color: colors.inkMuted, marginBottom: 4 },
  invoiceCount: { ...typography.caption, color: colors.primary, fontWeight: '600' },
  
  riskBadge: {
    alignItems: 'flex-end',
    backgroundColor: colors.severity.blockedBg,
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderRadius: radii.md,
  },
  riskAmount: { ...typography.heading2, color: colors.severity.blocked },
  riskLabel: { ...typography.caption, color: colors.severity.blocked, opacity: 0.8 },
});
