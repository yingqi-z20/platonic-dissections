// When the first two indices coincide their angular exponent is w_l.
// For l=0 both signs have the same zero angle.
int terms(int i,int j,int l) {
    if (!j && !l) return 0;
    int q = r[i] * (a[j]*a[l]+b[j]*b[l]);
    if (i == j) {
        if (l==0) q -= r[i] / 2 * 2;
        else q -= a[i]/2*2*a[l] + b[i]/2*2*b[l];
    }
    return q;
}
