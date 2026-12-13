export interface Session {
  readonly displayName: string;
  readonly initials: string;
  readonly organization: string;
  readonly secondFactorDone: boolean;
}
